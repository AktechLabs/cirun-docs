#!/usr/bin/env python3
"""Per-minute prices of runners in a customer's own AWS, GCP and Azure account.

Prints the Markdown tables of docs/reference/runner_cost.md. Python 3.9+,
standard library only, no credentials needed:

    python3 scripts/runner-prices.py

Sources:
  AWS    on-demand, EBS gp3 and public IPv4 from the public price list
         (pricing.us-east-1.amazonaws.com). Spot from DescribeSpotPriceHistory
         through the aws CLI: the 7-day time-weighted average of the cheapest
         zone. That call needs AWS credentials; without them the spot column
         says to see AWS's page.
  GCP    the public pricing pages on cloud.google.com, as rendered for
         us-central1 (the Cloud Billing catalog API needs a key).
  Azure  the public Retail Prices API (prices.azure.com).

Monthly disk prices are divided by 730 hours, an average month.
"""

import csv
import html
import io
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

HOURS_PER_MONTH = 730
UA = {"User-Agent": "runner-prices/1"}


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        return r.read().decode("utf-8")


# ---------------------------------------------------------------- AWS

AWS_REGION = "us-east-1"
AWS_EC2_CSV = (
    "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/"
    + AWS_REGION + "/index.csv"
)
AWS_VPC_JSON = (
    "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonVPC/current/"
    + AWS_REGION + "/index.json"
)

# cirun's root disks: 100 GB gp3 at 6000 IOPS / 500 MiB/s, or 30 GB at
# 3000 / 125 for -ram labels. A one-line label without a disk option gets 75 GB gp3
# at gp3's included 3000 IOPS / 125 MiB/s.
DISK_DEFAULT = (100, 6000, 500)
DISK_RAM = (30, 3000, 125)
DISK_LABEL = (75, 3000, 125)

# (label, instance type, architecture, disk)
AWS_DEFAULTS = [
    ("`cirun-x64`", "m8azn.xlarge", "x64", DISK_DEFAULT),
    ("`cirun-x64-ram`", "m8azn.xlarge", "x64", DISK_RAM),
    ("`cirun-arm64`", "m9g.xlarge", "arm64", DISK_DEFAULT),
    ("`cirun-arm64-ram`", "m9g.xlarge", "arm64", DISK_RAM),
    ("`cirun-x64` fallback", "m8azn.3xlarge", "x64", DISK_DEFAULT),
    ("`cirun-arm64` fallback", "c9gd.2xlarge", "arm64", DISK_DEFAULT),
    ("`cirun-arm64` fallback", "c9g.2xlarge", "arm64", DISK_DEFAULT),
]
AWS_SIZES = [
    ("m8i.large", "x64"),
    ("m8i.xlarge", "x64"),
    ("m8i.2xlarge", "x64"),
    ("m8i.4xlarge", "x64"),
    ("m8i.8xlarge", "x64"),
    ("m9g.large", "arm64"),
    ("m9g.2xlarge", "arm64"),
    ("m9g.4xlarge", "arm64"),
    ("m9g.8xlarge", "arm64"),
]


def aws_price_list(instance_types):
    """On-demand Linux $/hour, vCPU and memory per instance type, and gp3 rates."""
    with urllib.request.urlopen(urllib.request.Request(AWS_EC2_CSV, headers=UA), timeout=600) as r:
        lines = io.TextIOWrapper(r, encoding="utf-8", newline="")
        for _ in range(5):  # FormatVersion, Disclaimer, Publication Date, Version, OfferCode
            next(lines)
        instances, gp3 = {}, {}
        for row in csv.DictReader(lines):
            usage = row["usageType"]
            if (
                row["TermType"] == "OnDemand"
                and row["Instance Type"] in instance_types
                and usage == "BoxUsage:" + row["Instance Type"]
                and row["Operating System"] == "Linux"
                and row["Tenancy"] == "Shared"
                and row["Pre Installed S/W"] == "NA"
                and row["License Model"] == "No License required"
                and row["CapacityStatus"] == "Used"
            ):
                instances[row["Instance Type"]] = (
                    float(row["PricePerUnit"]),
                    row["vCPU"],
                    row["Memory"].replace(".0 GiB", " GiB"),
                )
            elif row["TermType"] == "OnDemand" and usage in (
                "EBS:VolumeUsage.gp3",
                "EBS:VolumeP-IOPS.gp3",
                "EBS:VolumeP-Throughput.gp3",
            ):
                price = float(row["PricePerUnit"])
                if row["Unit"] == "GiBps-mo":  # throughput is listed per GiB/s
                    price /= 1024
                gp3[usage.split(":")[1].split(".")[0]] = price
    missing = set(instance_types) - set(instances)
    if missing or len(gp3) != 3:
        sys.exit(f"AWS price list: missing {sorted(missing)} or gp3 rates {gp3}")
    return instances, gp3


def aws_gp3_hourly(gp3, disk):
    size, iops, mibs = disk
    monthly = (
        size * gp3["VolumeUsage"]
        + max(iops - 3000, 0) * gp3["VolumeP-IOPS"]
        + max(mibs - 125, 0) * gp3["VolumeP-Throughput"]
    )
    return monthly / HOURS_PER_MONTH


def aws_public_ipv4_hourly():
    offer = json.loads(fetch(AWS_VPC_JSON))
    for sku, product in offer["products"].items():
        if product["attributes"].get("usagetype") == "USE1-PublicIPv4:InUseAddress":
            for term in offer["terms"]["OnDemand"][sku].values():
                for dim in term["priceDimensions"].values():
                    return float(dim["pricePerUnit"]["USD"])
    sys.exit("AWS VPC price list: no in-use public IPv4 price")


def spot_average(records, start, end):
    """Time-weighted average spot price of the cheapest zone over [start, end).

    records are DescribeSpotPriceHistory entries. Each price holds from its
    timestamp until the zone's next one; a price stamped before start (AWS
    returns the one in effect at start) counts from start.
    """
    by_zone = {}
    for r in records:
        at = datetime.fromisoformat(r["Timestamp"].replace("Z", "+00:00"))
        by_zone.setdefault(r["AvailabilityZone"], []).append((at, float(r["SpotPrice"])))
    averages = []
    for points in by_zone.values():
        points.sort()
        total = weight = 0.0
        for i, (at, price) in enumerate(points):
            until = points[i + 1][0] if i + 1 < len(points) else end
            seconds = (min(until, end) - max(at, start)).total_seconds()
            if seconds > 0:
                total += price * seconds
                weight += seconds
        if weight:
            averages.append(total / weight)
    return min(averages)


def aws_spot_hourly(instance_type, end):
    """7-day spot average of the cheapest zone, or None without AWS access."""
    start = end - timedelta(days=7)
    try:
        out = subprocess.run(
            [
                "aws", "ec2", "describe-spot-price-history",
                "--region", AWS_REGION,
                "--instance-types", instance_type,
                "--product-descriptions", "Linux/UNIX",
                "--start-time", start.isoformat(),
                "--end-time", end.isoformat(),
                "--output", "json",
            ],
            capture_output=True, text=True, timeout=300, check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    records = json.loads(out)["SpotPriceHistory"]
    return spot_average(records, start, end) if records else None


# ---------------------------------------------------------------- GCP

GCP_REGION = "Iowa (us-central1)"
GCP_ON_DEMAND = "https://cloud.google.com/products/compute/pricing/general-purpose"
GCP_SPOT = "https://cloud.google.com/spot-vms/pricing"
GCP_DISKS = "https://cloud.google.com/compute/disks-image-pricing"
GCP_NETWORK = "https://cloud.google.com/vpc/network-pricing"
GCP_DISK_GB = 120  # boot disk; E2 and T2A default to Standard persistent disk
GCP_TYPES = [
    ("e2-standard-2", "x64"),
    ("e2-standard-4", "x64"),
    ("e2-standard-8", "x64"),
    ("e2-standard-16", "x64"),
    ("e2-standard-32", "x64"),
    ("t2a-standard-2", "arm64"),
    ("t2a-standard-4", "arm64"),
    ("t2a-standard-8", "arm64"),
    ("t2a-standard-16", "arm64"),
    ("t2a-standard-32", "arm64"),
]

_GCP_SELECTED = re.compile(r'aria-selected="true" data-value="([^"]*\([a-z0-9-]+\))"')
_ROW = re.compile(r"<tr\b.*?</tr>", re.S)
_CELL = re.compile(r"<t[dh]\b.*?</t[dh]>", re.S)
_HOURLY = re.compile(r"\$([0-9.]+) / 1 (?:gibibyte )?hour")


def _text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def gcp_rows(page):
    """Rows of the tables a Google Cloud pricing page shows for GCP_REGION.

    Each table sits under its own region picker, which the page renders with
    us-central1 selected; a row belongs to the picker closest above it.
    Returns {first cell: [other cells]}, keeping the first row of a label.
    """
    pickers = [(m.start(), m.group(1)) for m in _GCP_SELECTED.finditer(page)]
    rows = {}
    for m in _ROW.finditer(page):
        above = [region for at, region in pickers if at < m.start()]
        if not above or above[-1] != GCP_REGION:
            continue
        cells = [_text(c) for c in _CELL.findall(m.group(0))]
        if cells and cells[0] not in rows:
            rows[cells[0]] = cells[1:]
    return rows


def gcp_hourly(rows, label, cell=-1):
    """The last $/hour figure in a row's cell (tiered cells list the paid tier last)."""
    try:
        return float(_HOURLY.findall(rows[label][cell])[-1])
    except (KeyError, IndexError):
        sys.exit(f"GCP pricing page: no hourly price for {label!r}")


# ---------------------------------------------------------------- Azure

AZURE_REGION = "eastus"
AZURE_API = "https://prices.azure.com/api/retail/prices"
AZURE_DISK = "P4 LRS Disk"  # Premium SSD up to 32 GiB: Canonical's 30 GB Ubuntu image
# (size, architecture, vCPU, memory): the Dsv5 and Dpsv5 size tables.
AZURE_SIZES = [
    ("Standard_D2s_v5", "x64", "2", "8 GiB"),
    ("Standard_D4s_v5", "x64", "4", "16 GiB"),
    ("Standard_D8s_v5", "x64", "8", "32 GiB"),
    ("Standard_D16s_v5", "x64", "16", "64 GiB"),
    ("Standard_D32s_v5", "x64", "32", "128 GiB"),
    ("Standard_D2ps_v5", "arm64", "2", "8 GiB"),
    ("Standard_D4ps_v5", "arm64", "4", "16 GiB"),
    ("Standard_D8ps_v5", "arm64", "8", "32 GiB"),
    ("Standard_D16ps_v5", "arm64", "16", "64 GiB"),
    ("Standard_D32ps_v5", "arm64", "32", "128 GiB"),
]


def azure_items(odata_filter):
    url = AZURE_API + "?" + urllib.parse.urlencode({"$filter": odata_filter})
    items = []
    while url:
        page = json.loads(fetch(url))
        items += page["Items"]
        url = page.get("NextPageLink")
    return items


def azure_vm_hourly(size):
    """(spot, on-demand) Linux $/hour."""
    prices = {}
    for i in azure_items(
        f"armRegionName eq '{AZURE_REGION}' and serviceName eq 'Virtual Machines' "
        f"and armSkuName eq '{size}' and priceType eq 'Consumption'"
    ):
        if i["productName"].endswith("Windows") or i["unitOfMeasure"] != "1 Hour":
            continue
        if i["skuName"] == size:
            prices["on_demand"] = i["retailPrice"]
        elif i["skuName"] == size + " Spot":
            prices["spot"] = i["retailPrice"]
    if len(prices) != 2:
        sys.exit(f"Azure: no Linux spot and on-demand price for {size}: {prices}")
    return prices["spot"], prices["on_demand"]


def azure_disk_hourly():
    for i in azure_items(
        f"armRegionName eq '{AZURE_REGION}' and productName eq 'Premium SSD Managed Disks' "
        f"and meterName eq '{AZURE_DISK}' and priceType eq 'Consumption'"
    ):
        if i["unitOfMeasure"] == "1/Month":
            return i["retailPrice"] / HOURS_PER_MONTH
    sys.exit(f"Azure: no price for {AZURE_DISK}")


# ---------------------------------------------------------------- output

def per_minute(hourly):
    return f"${hourly / 60:.6f}"


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(lines)


def main():
    now = datetime.now(timezone.utc).replace(microsecond=0)
    print(f"Prices as of {now:%Y-%m-%d} (UTC)\n")

    # AWS
    types = {t for _, t, _, _ in AWS_DEFAULTS} | {t for t, _ in AWS_SIZES}
    instances, gp3 = aws_price_list(types)
    ipv4 = aws_public_ipv4_hourly()
    spot = {t: aws_spot_hourly(t, now) for t in sorted(types)}

    def aws_row(itype, arch, disk):
        price, vcpu, memory = instances[itype]
        extra = aws_gp3_hourly(gp3, disk) + ipv4
        s = spot[itype]
        return [
            f"`{itype}`", f"{vcpu} / {memory}", arch,
            per_minute(s + extra) if s is not None else "see AWS's page",
            per_minute(price + extra),
        ]

    head = ["Instance type", "vCPU / memory", "Architecture", "Spot per minute", "On-demand per minute"]
    print("## AWS defaults\n")
    print(table(["Label"] + head, [[label] + aws_row(t, a, d) for label, t, a, d in AWS_DEFAULTS]))
    print("\n## AWS other sizes\n")
    print(table(head, [aws_row(t, a, DISK_DEFAULT) for t, a in AWS_SIZES]))
    saving = aws_gp3_hourly(gp3, DISK_DEFAULT) - aws_gp3_hourly(gp3, DISK_LABEL)
    print(
        f"\ngp3 per hour: 100 GB 6000/500 ${aws_gp3_hourly(gp3, DISK_DEFAULT):.6f}, "
        f"30 GB 3000/125 ${aws_gp3_hourly(gp3, DISK_RAM):.6f}, "
        f"75 GB 3000/125 ${aws_gp3_hourly(gp3, DISK_LABEL):.6f} "
        f"({per_minute(saving)} per minute less than 100 GB 6000/500); public IPv4 ${ipv4}/hour"
    )

    # GCP
    on_demand, spot_page = gcp_rows(fetch(GCP_ON_DEMAND)), gcp_rows(fetch(GCP_SPOT))
    disk = GCP_DISK_GB * gcp_hourly(gcp_rows(fetch(GCP_DISKS)), "Standard provisioned space")
    network = gcp_rows(fetch(GCP_NETWORK))
    ip_standard = gcp_hourly(network, "Static and ephemeral IP addresses in use on standard VM instances")
    ip_spot = gcp_hourly(network, "Static and ephemeral IP addresses in use on preemptible and Spot VM instances")
    rows = []
    for mtype, arch in GCP_TYPES:
        if mtype not in on_demand:
            sys.exit(f"GCP on-demand page: no row for {mtype}")
        vcpu, memory = on_demand[mtype][0], on_demand[mtype][1]
        rows.append([
            f"`{mtype}`", f"{vcpu} / {memory}", arch,
            per_minute(gcp_hourly(spot_page, mtype) + disk + ip_spot),
            per_minute(gcp_hourly(on_demand, mtype, cell=2) + disk + ip_standard),
        ])
    print("\n## GCP\n")
    print(table(head, rows))
    print(f"\n{GCP_DISK_GB} GB standard disk ${disk:.6f}/hour; external IP ${ip_standard}/hour, ${ip_spot}/hour on spot")

    # Azure
    disk = azure_disk_hourly()
    rows = []
    for size, arch, vcpu, memory in AZURE_SIZES:
        s, d = azure_vm_hourly(size)
        rows.append([f"`{size}`", f"{vcpu} / {memory}", arch, per_minute(s + disk), per_minute(d + disk)])
    print("\n## Azure\n")
    print(table(head, rows))
    print(f"\n{AZURE_DISK} ${disk:.6f}/hour")


if __name__ == "__main__":
    main()
