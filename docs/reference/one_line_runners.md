---
id: one-line
description: Spinup runners with one line change
image: "https://cirun.io/cirun-summary-image-v4.png"
keywords: [Cirun, one-line, Runners, labels]
---

# Faster, Better, Cheaper runners with one line change

You don't need a `.cirun.yml` file to get GitHub Actions runners on your cloud. After you have
connected your cloud provider, describe the machine you want in the `runs-on` label of your
workflow, `.github/workflows/<YOUR_WORKFLOW_NAME>.yml`:

```yml
  runs-on: "cirun/aws/t3.large/50gb--${{ github.run_id }}"
```

This launches a `t3.large` with a 50 GB disk on your AWS account, running the latest Ubuntu 26.04 LTS.

## Label format

```
cirun/<cloud>/<instance type>[+<instance type>...][/<N>gb][/spot]--<unique suffix>
```

| Part | Meaning |
|---|---|
| `<cloud>` | `aws`, `gcp` or `azure` |
| `<instance type>` | The instance type, spelled exactly as your cloud names it, e.g. `t3.large`, `e2-standard-4`, `Standard_D4s_v3` |
| `+<instance type>` | Fallback instance types, tried in order when the previous one cannot be launched |
| `<N>gb` | Disk size, from 10 to 2048 GB |
| `spot` | Use a spot (preemptible) instance |
| `--<unique suffix>` | Makes the label unique per run, see [unique runner labels](unique_runners_per_job.md) |

The cloud and instance types come first. Disk size and `spot` are optional and can come in any order.

## Examples

```yml
# AWS t3.large
runs-on: "cirun/aws/t3.large--${{ github.run_id }}"

# AWS t3.large, falling back to t2.large, with a 50 GB disk
runs-on: "cirun/aws/t3.large+t2.large/50gb--${{ github.run_id }}"

# AWS Graviton (Arm)
runs-on: "cirun/aws/t4g.large--${{ github.run_id }}"

# GCP spot instance with a 100 GB disk
runs-on: "cirun/gcp/e2-standard-4/100gb/spot--${{ github.run_id }}"

# Azure
runs-on: "cirun/azure/Standard_D4s_v3--${{ github.run_id }}"
```

## Defaults

| Cloud | Region | Disk when not set |
|---|---|---|
| AWS | `eu-west-1` | 75 GB |
| GCP | `us-central1-b` | 120 GB |
| Azure | `eastus` | Image default |

The runner uses the latest official Ubuntu 26.04 LTS image. Arm instance types (e.g. AWS `t4g`,
GCP `t2a`, Azure `Standard_D4ps_v5`) get the arm64 image, all others the amd64 image. Each fallback
instance type gets the image that matches its own CPU architecture.

To choose the region, image, GPU or any other setting, use a [`.cirun.yml`](yaml.md) instead.

## Rules

- A runner in your `.cirun.yml` (or organization `.cirun.global.yml`) whose label matches always wins.
  The label is read as a machine description only when no configured runner matches.
- Use `+` between instance types, not a comma. A comma splits the label in two when the runner
  registers with GitHub, and the job would never be picked up.
- When a job uses a `cirun/<cloud>/...` label, all labels in its `runs-on` may contain only letters,
  digits and `. _ - + /`, and be at most 256 characters long.
- Use one `cirun/<cloud>/...` label per job.
- A mistyped label (unknown option, invalid instance type or disk size) fails the job with an error
  check run on the commit that explains the format.

:::note
GCP `c4a` and `n4a` instance types cannot be launched from a label yet.
:::

## Runners without a `.cirun.yml`

When your repository has no `.cirun.yml`, your organization has no `.cirun.global.yml` and you have
connected AWS, any label that starts with `cirun` gets a runner on your AWS account:

| Label | Machine |
|---|---|
| contains `arm64`, e.g. `cirun-arm64` | `m9g.xlarge` (4 vCPU, 16 GB), falling back to `c9gd.2xlarge` and `c9g.2xlarge` limited to 4 cores (16 GB), cirun's Ubuntu 24.04 arm64 image, job folder and Docker's data on the root disk (on the local NVMe disk for `c9gd.2xlarge`) |
| any other, e.g. `cirun-x64` | `m8azn.xlarge` (4 vCPU, 16 GB), falling back to `m8azn.3xlarge` limited to 4 cores, cirun's Ubuntu 24.04 x64 image, job folder and Docker's data on the root disk |

Nothing is kept in RAM, so a job can write more than the machine's memory.

To put the job folder and Docker's data in RAM, end the label with `-ram`, e.g. `cirun-x64-ram` or
`cirun-arm64-ram`: the same runner, with the job folder on a tmpfs of half the machine's memory (about 8 GB)
and Docker's data (images, containers and build cache) on one of 40% (about 6 GB). Small-file work,
`fsync` and image layers then run at memory speed, but what a job writes there counts against the memory
it has. A job that writes more than that fails with "No space left on device", and its later steps
cannot start either, since the runner keeps each step's script in the job folder. For other sizes, or only
one of the two in RAM, use a `.cirun.yml` with [`workspace_tmpfs`](yaml.md#job-folder-in-ram-linux) and
[`docker_tmpfs`](yaml.md#dockers-data-in-ram-linux).

Both are spot instances in `us-east-1`, then `us-east-2`, falling back to on-demand. They have a
100 GB gp3 disk at 6000 IOPS and 500 MiB/s (`-ram` labels, whose job folder and Docker's data are in RAM, get 30 GB at 3000 IOPS and 125 MiB/s), [cirun's cache](../caching/index.md) with the Docker
builder state kept between jobs, and the job folder at `/home/runnerx/x/w` (`$GITHUB_WORKSPACE` is
`/home/runnerx/x/w/<repo>/<repo>`). It is shorter than a runner's usual
`/home/runnerx/actions-runner/_work`, so tools that handle every file by its path run faster, and at the same
depth, so caches of paths outside the workspace (for example `~/.cache`) restore as they were saved.

```yml
  runs-on: "cirun-x64--${{ github.run_id }}"
  # with the job folder and Docker in RAM: runs-on: "cirun-x64-ram--${{ github.run_id }}"
```

## Predefined labels

If you have not connected AWS, these labels launch a predefined runner when your repository has no
`.cirun.yml`:

| Label | Machine |
|---|---|
| `cirun-aws-t2-large-ubuntu2204` | AWS `t2.large`, Ubuntu 22.04, `eu-west-1` |
| `cirun-aws-g4dn-xlarge-nvidia-ubuntu2204` | AWS `g4dn.xlarge` with NVIDIA GPU, Ubuntu 22.04, `eu-west-1` |
| `cirun-gcp-n1-standard-1-ubuntu2204` | GCP `n1-standard-1`, Ubuntu 22.04 |
| `cirun-gcp-n1-standard-1-nvidia-tesla-t4-ubuntu2204` | GCP `n1-standard-1` with NVIDIA Tesla T4, Ubuntu 22.04, tried across several US zones |
| `cirun-azure-standard-ds1-v2-ubuntu1804` | Azure `Standard_DS1_v2`, Ubuntu 18.04 |

```yml
  runs-on: "cirun-aws-t2-large-ubuntu2204--${{ github.run_id }}"
```
