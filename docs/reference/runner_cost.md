---
id: runner-cost
description: What cirun runners cost per minute on AWS, GCP and Azure
image: "https://cirun.io/cirun-summary-image-v4.png"
keywords: [Cirun, cost, price, spot, on-demand, AWS, GCP, Azure]
---

# Runner cost

cirun runs your runners in your own cloud account, and your cloud bills you for them directly.
cirun's plan fee is separate, see [cirun pricing](https://cirun.io/pricing).

The tables below show what one Linux runner costs per minute in US dollars, **as of 2026-12-24**.
Each price includes the instance, its root disk and, where the cloud charges for one, its public
IPv4 address. It does not include data transfer, cache storage or taxes. Spot prices move, so check
your cloud's page before you rely on a spot figure.

## Billing granularity

| Cloud | How a runner is billed |
|---|---|
| AWS | Per second, with a minimum of 60 seconds ([AWS On-Demand pricing](https://aws.amazon.com/ec2/pricing/on-demand/)) |
| GCP | Per second, with a minimum of 1 minute ([Compute Engine pricing](https://cloud.google.com/compute/vm-instance-pricing)) |
| Azure | Per full minute ([Azure Linux virtual machines pricing](https://azure.microsoft.com/en-us/pricing/details/virtual-machines/linux/)) |

Billing starts when the instance launches, so the time a runner takes to boot is billed too.

## AWS

Region `us-east-1`. Each price includes:

- the instance,
- a 100 GB gp3 root disk at 6000 IOPS and 500 MiB/s ($0.052 an hour). Labels ending in `-ram`
  get 3000 IOPS and 125 MiB/s ($0.011 an hour),
- a public IPv4 address ($0.005 an hour), which AWS gives every instance in a default subnet.

Spot prices on AWS differ by zone and change over time. See
[AWS Spot pricing](https://aws.amazon.com/ec2/spot/pricing/) for the current price in `us-east-1`
and add the disk and IPv4 figures above.

### cirun's defaults

These run [when your repository has no `.cirun.yml`](one_line_runners.md#runners-without-a-cirunyml).
When the first instance type has no capacity, cirun tries the fallback types. cirun limits a
fallback type to 4 cores, but AWS bills the full instance type.

| Label | Instance type | vCPU / memory | Architecture | Spot per minute | On-demand per minute |
|---|---|---|---|---|---|
| `cirun-x64` | `m8azn.xlarge` | 4 / 16 GiB | x64 | see AWS's page | $0.007833 |
| `cirun-x64-ram` | `m8azn.xlarge` | 4 / 16 GiB | x64 | see AWS's page | $0.007148 |
| `cirun-arm64` | `m9g.xlarge` | 4 / 16 GiB | arm64 | see AWS's page | $0.004212 |
| `cirun-arm64-ram` | `m9g.xlarge` | 4 / 16 GiB | arm64 | see AWS's page | $0.003527 |
| `cirun-x64` fallback | `m8azn.3xlarge` | 12 / 48 GiB | x64 | see AWS's page | $0.021597 |
| `cirun-arm64` fallback | `c9gd.2xlarge` | 8 / 16 GiB | arm64 | see AWS's page | $0.008071 |
| `cirun-arm64` fallback | `c9g.2xlarge` | 8 / 16 GiB | arm64 | see AWS's page | $0.006747 |

### Other sizes

Priced with the same disk and IPv4 address as `cirun-x64`. A [one-line label](one_line_runners.md)
without a disk option, such as `cirun/aws/m8i.large`, gets a 75 GB gp3 disk at 3000 IOPS and
125 MiB/s instead, which costs $0.000731 less per minute.

| Instance type | vCPU / memory | Architecture | Spot per minute | On-demand per minute |
|---|---|---|---|---|
| `m8i.large` | 2 / 8 GiB | x64 | see AWS's page | $0.002715 |
| `m8i.xlarge` | 4 / 16 GiB | x64 | see AWS's page | $0.004479 |
| `m8i.2xlarge` | 8 / 32 GiB | x64 | see AWS's page | $0.008007 |
| `m8i.4xlarge` | 16 / 64 GiB | x64 | see AWS's page | $0.015063 |
| `m8i.8xlarge` | 32 / 128 GiB | x64 | see AWS's page | $0.029175 |
| `m9g.large` | 2 / 8 GiB | arm64 | see AWS's page | $0.002582 |
| `m9g.2xlarge` | 8 / 32 GiB | arm64 | see AWS's page | $0.007474 |
| `m9g.4xlarge` | 16 / 64 GiB | arm64 | see AWS's page | $0.013996 |
| `m9g.8xlarge` | 32 / 128 GiB | arm64 | see AWS's page | $0.027042 |

## GCP

Region `us-central1`, where cirun's default zone `us-central1-b` is. Each price includes:

- the machine type,
- the 120 GB boot disk cirun creates. E2 and T2A machine types get a standard persistent disk by
  default ($0.04 per GB a month),
- an external IPv4 address ($0.005 an hour, $0.0025 an hour on spot). To run without one, see
  [Disable public IP address for GCP](yaml.md#disable-public-ip-address-for-gcp).

Spot prices are Google's current spot prices for `us-central1`.

| Instance type | vCPU / memory | Architecture | Spot per minute | On-demand per minute |
|---|---|---|---|---|
| `e2-standard-2` | 2 / 8 GiB | x64 | $0.000821 | $0.001310 |
| `e2-standard-4` | 4 / 16 GiB | x64 | $0.001492 | $0.002427 |
| `e2-standard-8` | 8 / 32 GiB | x64 | $0.002832 | $0.004660 |
| `e2-standard-16` | 16 / 64 GiB | x64 | $0.005513 | $0.009128 |
| `e2-standard-32` | 32 / 128 GiB | x64 | $0.010874 | $0.018063 |
| `t2a-standard-2` | 2 / 8 GiB | arm64 | $0.000840 | $0.001476 |
| `t2a-standard-4` | 4 / 16 GiB | arm64 | $0.001528 | $0.002760 |
| `t2a-standard-8` | 8 / 32 GiB | arm64 | $0.002904 | $0.005326 |
| `t2a-standard-16` | 16 / 64 GiB | arm64 | $0.005657 | $0.010460 |
| `t2a-standard-32` | 32 / 128 GiB | arm64 | $0.011164 | $0.020726 |

## Azure

Region `eastus`. Each price includes:

- the VM size,
- a Premium SSD OS disk the size of the image. Canonical's Ubuntu image is 30 GB, billed as a
  P4 disk ($5.28 a month).

Azure runners get no public IP address by default, so there is no IP charge. To add one, see
[Enable public IP address for Azure](yaml.md#enable-public-ip-address-for-azure).

Spot prices are Azure's current spot prices for `eastus`.

| Instance type | vCPU / memory | Architecture | Spot per minute | On-demand per minute |
|---|---|---|---|---|
| `Standard_D2s_v5` | 2 / 8 GiB | x64 | $0.000458 | $0.001721 |
| `Standard_D4s_v5` | 4 / 16 GiB | x64 | $0.000796 | $0.003321 |
| `Standard_D8s_v5` | 8 / 32 GiB | x64 | $0.001472 | $0.006521 |
| `Standard_D16s_v5` | 16 / 64 GiB | x64 | $0.002823 | $0.012921 |
| `Standard_D32s_v5` | 32 / 128 GiB | x64 | $0.005525 | $0.025721 |
| `Standard_D2ps_v5` | 2 / 8 GiB | arm64 | $0.000392 | $0.001404 |
| `Standard_D4ps_v5` | 4 / 16 GiB | arm64 | $0.000663 | $0.002687 |
| `Standard_D8ps_v5` | 8 / 32 GiB | arm64 | $0.001206 | $0.005254 |
| `Standard_D16ps_v5` | 16 / 64 GiB | arm64 | $0.002291 | $0.010387 |
| `Standard_D32ps_v5` | 32 / 128 GiB | arm64 | $0.004461 | $0.020654 |

## Where the prices come from

- AWS: the public [AWS Price List](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/price-changes.html)
  for EC2, EBS and public IPv4 addresses in `us-east-1`.
- GCP: Google's [general-purpose machine](https://cloud.google.com/products/compute/pricing/general-purpose),
  [Spot VM](https://cloud.google.com/spot-vms/pricing), [disk](https://cloud.google.com/compute/disks-image-pricing)
  and [network](https://cloud.google.com/vpc/network-pricing) pricing pages for `us-central1`.
- Azure: the [Azure Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)
  for `eastus`.

Monthly disk prices are divided by 730 hours, an average month.
