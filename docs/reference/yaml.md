---
id: yaml
description: API documentation for Cirun.yml file.
image: "https://cirun.io/cirun-summary-image-v4.png"
keywords: [Cirun, Runners, Fallback_runners, Yaml runners]
---

# Cirun configuration

<head>
  <body className="other-extra-body-class" />
  <title>Cirun Docs</title>
  <meta data-rh="true" name="twitter:card" content="summary_large_image" />
  <meta name="twitter:site" content="https://docs.cirun.io" />
  <meta name="twitter:title" content="Cirun Documentation" />
  <meta name="twitter:description" content="API documentation for Cirun.yml file." />
  <meta name="twitter:image" content="https://docs.cirun.io/img/cirun-summary-image-v4.png" />
</head>

File: `.cirun.yml`

API documentation for Cirun.yml file.

## Runners: `runners`

It contains the spec for the runners that will be spun on each commit.

```yml
runners:
  - name: gpu-runner
    cloud: gcp
    gpu: nvidia-tesla-t4
    instance_type: n1-standard-1
    machine_image: ubuntu-minimal-2004-lts
    preemptible: true
    labels:
      - cirun-gpu-runner
```

### Name: `name`

Name of the runner.

### Cloud: `cloud`

Name of the cloud provider, here are the possible options:

- Google Cloud Platform

```yml
cloud: gcp
```

- Amazon Web Services

```yml
cloud: aws
```

- DigitalOcean

```yml
cloud: do
```

- Azure

```yml
cloud: azure
```

- Openstack

```yml
cloud: openstack
```

- Oracle

```yml
cloud: oracle
```

- Vast.ai

```yml
cloud: vast_ai
```

### GPU: `gpu`

Name of the GPU if runner is required with a GPU. See Cloud provider's
documentation for `gpu` names.

```yml
gpu: nvidia-tesla-t4
```

:::note
This flag also installs nvidia-drivers in the given VM
:::

:::note
For using GPUs on AWS, we recommend using **NVIDIA Deep Learning AMI** from AWS
Marketplace. See the Custom Images section for the documentation on how to use
that. Also note this flag is not required for **NVIDIA Deep Learning AMI** image
on AWS.
:::

### Instance Type: `instance_type`

Name of the instance depending on the cloud provider.

```yml
instance_type: n1-standard-1  # For GCP
```

```yml
instance_type: t3.nano  # For AWS
```

```yml
instance_type: s-1vcpu-1gb  # For DigitalOcean
```

```yml
instance_type: Standard_DS1_v2  # For Azure
```

```yml
instance_type: m1.small  # For Openstack
```

```yml
instance_type: 1xRTX_4090  # For Vast.ai (format: {count}x{gpu_model})
```

### Machine Image: `machine_image`

The OS image for the runner.

#### GCP

GCP supports two types of images with multiple format options:

**Custom Images** (disk images created from instances or uploaded):
```yml
# Simple name (searches in ubuntu-os-cloud project by default)
machine_image: ubuntu-minimal-2004-lts

# Project-scoped format (project:image) - recommended for custom images
machine_image: "my-project:my-custom-image"

# Full projects path
machine_image: "projects/my-project/global/images/my-custom-image"

# HTTP self-link URL
machine_image: "https://www.googleapis.com/compute/v1/projects/my-project/global/images/my-image"
```

**Machine Images** (snapshots of entire VM instances including attached disks):
```yml
# Project-scoped format (project:image)
machine_image: "my-project:my-machine-image"

# Full projects path
machine_image: "projects/my-project/global/machineImages/my-machine-image"

# HTTP self-link URL
machine_image: "https://www.googleapis.com/compute/beta/projects/my-project/global/machineImages/my-machine-image"
```

#### AWS

Amazon Machine image ID

```yml
machine_image: ami-06fd8a495a537da8b
```

#### DigitalOcean

Slug of the machine image, can be obtained from DigitalOcean CLI via:
`doctl compute image list --public`

```yml
machine_image: ubuntu-20-04-x64
```

#### Azure

Azure supports these formats for specifying machine images:

**1. URN String Format (Marketplace/Platform Images)**

Colon-separated string format for Azure Marketplace and platform images.

**Syntax:** `"publisher:offer:sku:version"`

```yml
# Ubuntu 22.04 LTS
machine_image: "Canonical:0001-com-ubuntu-server-jammy:22_04-lts:latest"

# Ubuntu 20.04 LTS
machine_image: "Canonical:0001-com-ubuntu-server-focal:20_04-lts:latest"

# Windows 11 Pro
machine_image: "MicrosoftWindowsDesktop:windows-11:win11-23h2-pro:latest"
```

**Complete example:**
```yml
runners:
  - name: azure-ubuntu-runner
    cloud: azure
    region: eastus
    instance_type: Standard_D2pls_v5
    machine_image: "Canonical:0001-com-ubuntu-server-jammy:22_04-lts:latest"
    labels:
      - cirun-runner
```

**2. YAML Object Format (Marketplace/Platform Images)**

Explicit structure with four separate fields. Equivalent to URN format but more readable.

**Syntax:**
```yml
machine_image:
  publisher: <publisher>
  offer: <offer>
  sku: <sku>
  version: <version>
```

**Complete example:**
```yml
runners:
  - name: azure-windows-runner
    cloud: azure
    region: uksouth
    instance_type: Standard_B8als_v2
    machine_image:
      publisher: MicrosoftWindowsDesktop
      offer: windows-11
      sku: win11-23h2-pro
      version: latest
    labels:
      - cirun-runner
```

**3. Custom Image Resource ID (Custom Images)**

Full Azure resource path for custom images you've created.

**3a. Regular Managed Images**

For custom disk images created from VMs or uploaded.

**Syntax:** `/subscriptions/{subscriptionId}/resourceGroups/{resourceGroup}/providers/Microsoft.Compute/images/{imageName}`

```yml
runners:
  - name: azure-custom-image-runner
    cloud: azure
    region: uksouth
    instance_type: Standard_D2s_v3
    machine_image: "/subscriptions/your-subscription-id/resourceGroups/your-resource-group/providers/Microsoft.Compute/images/your-custom-image"
    labels:
      - cirun-runner
```

**3b. Shared Image Gallery Images**

For images stored in Azure Shared Image Galleries, including specialized images.

**Syntax:** `/subscriptions/{subscriptionId}/resourceGroups/{resourceGroup}/providers/Microsoft.Compute/galleries/{galleryName}/images/{imageName}/versions/{version}`

```yml
runners:
  - name: azure-gallery-image-runner
    cloud: azure
    region: uksouth
    instance_type: Standard_D2s_v3
    machine_image: "/subscriptions/your-subscription-id/resourceGroups/your-resource-group/providers/Microsoft.Compute/galleries/your-gallery/images/your-image/versions/1.0.0"
    labels:
      - cirun-runner
    extra_config:
      run_as: interactive  # Optional: for specialized Windows images
      runner_user: runner
      runner_path: "C:\\r"
      storageProfile:
        osDisk:
          diskSizeGB: 512
```

**4. Community Gallery Images**

Images shared publicly in an Azure community gallery, usable from any subscription.

**Syntax:** `/CommunityGalleries/{publicGalleryName}/Images/{imageName}/Versions/{version or latest}`

```yml
    machine_image: "/CommunityGalleries/your-public-gallery-name/Images/your-image/Versions/latest"
```

**5. cirun Ubuntu 24.04 images (Linux)**

`cirun-ubuntu-24.04-x64` and `cirun-ubuntu-24.04-arm64` are cirun's public Ubuntu 24.04 runner images: build tools, Docker with buildx and the GitHub Actions runner come pre-installed, so jobs skip those installs. cirun picks the newest version available in the runner's region (eastus, eastus2, westus2, centralus, westeurope, northeurope); in other regions the runner uses Canonical Ubuntu 24.04. The images support Gen2 sizes with NVMe disks, such as `Standard_F4as_v7` and `Standard_D4ps_v7`.

```yml
runners:
  - name: azure-ubuntu
    cloud: azure
    region: eastus2
    instance_type: Standard_F4as_v7
    machine_image: cirun-ubuntu-24.04-x64
    labels:
      - cirun-azure-ubuntu
```

**Discovering Images with Azure CLI**

```bash
# List popular marketplace images
az vm image list --output table

# Search for specific Ubuntu images
az vm image list --publisher Canonical --offer 0001-com-ubuntu-server-jammy --all --output table

# Search for Windows images
az vm image list --publisher MicrosoftWindowsDesktop --offer windows-11 --all --output table

# List your custom images
az image list --output table

# List shared image gallery images
az sig image-definition list --gallery-name <gallery-name> --resource-group <resource-group> --output table
```

**Special Considerations:**

- **Version Resolution:** When using `version: "latest"`, Cirun automatically resolves to the most recent version available.
- **Specialized Images:** Images with `os_state: Specialized` (pre-configured with user accounts) automatically skip OS profile configuration during VM creation.
- **Case Sensitivity:** Resource paths are case-insensitive for `resourceGroups` (both `resourceGroups` and `resourcegroups` work).
- **Extra Config:** Custom images can be combined with `extra_config` options like custom disk sizes, interactive runners, and network configurations.

#### Openstack

In OpenStack cloud by default you are provided with cirros image, you can also build your custom image and use them. You can see all your images in the dashboard or can also use the OpenStack CLI command `openstack image list`.

```yml
machine_image: cirros-0.5.2-x86_64-disk
```

#### Vast.ai

For container mode, use a Docker image URI. For VM mode, use a Vast.ai VM image.

```yml
# Container mode (default)
machine_image: nvidia/cuda:12.0.0-base-ubuntu22.04

# VM mode (requires extra_config.vm: true)
machine_image: vastai/kvm:ubuntu_cli_22.04-2025-11-21
```

### Preemptible: `preemptible`

Option to chose low cost instances, also knows as preemptible in GCP and Spot in AWS, default is `false`.
This is not applicable for DigitalOcean and Openstack as they don't support preemptible instances.

```yml
preemptible: true
```

### Region: `region`

Region to spin up runners in your cloud account.

```yml
region: us-central1-b  # Zone for GCP
```

### Labels: `labels`

Add label(s) to your runner definition, so that you can add the same or subset of
these labels in the "runs-on" param in .github/workflows/<workflow-name />.yml
So that this runner is created for running the workflow.

```yml
labels:
  - cirun-runner
  - cirun-gpu-runner
```

:::note Labels
Labels must start with prefix `cirun-`

:::

## Extra configuration: `extra_config`

This section is specific to the cloud provider and can be used to add extra configuration for the runner.

### AWS Extra Configuration

#### Custom Disk Size for AWS

To customize the root volume size for runners spun up on AWS:

```yml
    extra_config:
      BlockDeviceMappings:
        - DeviceName: /dev/sda1
          VolumeSize: 75
          VolumeType: gp2
```

Supported `BlockDeviceMappings` fields and their defaults:

| Field                       | Applies to          | Default     |
|-----------------------------|---------------------|-------------|
| `DeviceName`                | all                 | `/dev/sdc`  |
| `VolumeSize`                | all                 | `75` (GiB)  |
| `VolumeType`                | all                 | `gp2`       |
| `Throughput`                | `gp3` only          | `125` MiB/s |
| `Iops`                      | `gp3`, `io1`, `io2` | AWS default (gp3: 3000) |
| `VolumeInitializationRate`  | all (snapshot-backed) | not set (AWS default) |

#### High-throughput gp3 volume

`gp3` enforces a maximum ratio of **0.25 MiB/s per provisioned IOPS**
([AWS EBS gp3 docs](https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html)).
If you raise `Throughput`, raise `Iops` proportionally — the default
3000 IOPS only supports up to 750 MiB/s.

```yml
    extra_config:
      BlockDeviceMappings:
        - DeviceName: /dev/sda1
          VolumeSize: 60
          VolumeType: gp3
          Iops: 16000
          Throughput: 1000
```

#### Faster volume initialization from snapshots

When a volume is created from a snapshot-backed AMI (the common case),
EBS downloads snapshot blocks from S3 in the background. By default this
happens at a variable rate. `VolumeInitializationRate` lets you set a
fixed rate (100–300 MiB/s) so the volume is fully initialized faster —
useful for CI runners that hit cold blocks early in a job.

```yml
    extra_config:
      BlockDeviceMappings:
        - DeviceName: /dev/sda1
          VolumeSize: 100
          VolumeType: gp3
          VolumeInitializationRate: 300
```

See [AWS docs — Initialize Amazon EBS volumes](https://docs.aws.amazon.com/ebs/latest/userguide/initalize-volume.html)
for details and pricing.

#### CPU options for AWS

`CpuOptions` sets the number of CPU cores and threads per core the instance starts with, for example 4 full cores of an 8-vCPU instance type. AWS bills the full instance type whatever you set.

```yml
    extra_config:
      CpuOptions:
        CoreCount: 4
        ThreadsPerCore: 1
```

See [AWS docs: CPU options for Amazon EC2 instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-optimize-cpu.html) for the values each instance type supports.

#### Placement, subnet and network interfaces for AWS

These keys are passed to EC2's `RunInstances` with EC2's own field names, spelled exactly as EC2 spells them, at every level:

```yml
    extra_config:
      Placement:
        AvailabilityZone: eu-west-1c
        Tenancy: default
      SubnetId: subnet-0123456789abcdef0
```

To set the network interface yourself, give `NetworkInterfaces` instead of `SubnetId`:

```yml
    extra_config:
      NetworkInterfaces:
        - DeviceIndex: 0
          SubnetId: subnet-0123456789abcdef0
          AssociatePublicIpAddress: true
          Groups:
            - sg-0123456789abcdef0
```

- `Placement` takes any field of EC2's [Placement](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_Placement.html), for example `AvailabilityZone`, `Tenancy`, `GroupName` or `HostId`.
- A top-level `AvailabilityZone` is accepted too and is sent as `Placement.AvailabilityZone`.
- `SubnetId` and `NetworkInterfaces` cannot be used together: give the subnet in the interface.
- `NetworkInterfaces` needs exactly one interface with `DeviceIndex: 0`. EC2 creates the interfaces for each runner, so an existing interface (`NetworkInterfaceId`) or a fixed private address cannot be given: it could serve only one runner at a time.
- Cirun adds its own security group to the primary interface (EC2 refuses instance-level security groups beside network interfaces).
- A runner with any of these keys is launched only where they say: it is not moved to another zone when EC2 has no capacity.

### GCP Extra Configuration

#### Custom Disk Size for GCP

To customize the root volume size for runners spun up on GCP:

```yml
    extra_config:
      baseDisk:
        diskSizeGb: 101
      additionalDisk:
        diskSizeGb: 42
        diskType: "projects/<PROJECT-ID>/zones/<ZONE>/diskTypes/pd-balanced"
      existingDisk:
        deviceName: <DEVICE-NAME>
        diskSizeGb: 122
        source: "projects/<PROJECT-ID>/regions/<ZONE>/disks/<DISK-NAME>"
        type: PERSISTENT
        mode: READ_WRITE
        interface: SCSI
```

#### Project for GCP

To customize the project to deploy the runner in GCP, you can set the project id in the `extra_config` section.
The default `project_id` is the project id of the service account you have provided in the credentials on cirun
dashboard.

```yml
    extra_config:
      project_id: my-project-id
```

#### Network Interfaces for GCP

Custom network configuration for GCP instances. This is particularly important for certain instance types.

```yml
    extra_config:
      networkInterfaces:
        - network: "global/networks/default"
          accessConfigs:
            - type: ONE_TO_ONE_NAT
              name: "External NAT"
              networkTier: PREMIUM
```

**GVNIC Network Interface (Required for third-generation machine types: C3, N2, N2D, T2A):**

```yml
    extra_config:
      networkInterfaces:
        - nicType: GVNIC
          network: "global/networks/default"
          accessConfigs:
            - type: ONE_TO_ONE_NAT
              name: "External NAT"
              networkTier: PREMIUM
          stackType: IPV4_ONLY
          subnetwork: "projects/<PROJECT-ID>/regions/<REGION>/subnetworks/<SUBNET-NAME>"
```

#### Custom Images and GVNIC

:::note
When using third-generation machine types (C3, N2, N2D, T2A) or Confidential VM instances, your custom image must be created with the GVNIC guest OS feature. This is done during image creation with:

```bash
gcloud compute images create my-image --source-disk=my-disk --guest-os-features=GVNIC
```

To check if an existing image has the GVNIC feature:

```bash
gcloud compute images describe my-image --project=my-project --format="value(guestOsFeatures[].type)"
```

Additionally, you must configure GVNIC network interface in your runner configuration as shown above.

See [Using gVNIC](https://cloud.google.com/compute/docs/networking/using-gvnic) and [Machine Types](https://cloud.google.com/compute/docs/machine-resource#machine_type_comparison) for more details.
:::

#### Service Accounts for GCP

Configure service accounts for the instance.

```yml
    extra_config:
      serviceAccounts:
        - email: "my-service-account@my-project.iam.gserviceaccount.com"
          scopes:
            - "https://www.googleapis.com/auth/cloud-platform"
            - "https://www.googleapis.com/auth/compute"
```

#### Disable public IP address for GCP

By default, GCP runners are provisioned with an external (public) IP. Set `enable_public_ip: false` to provision runners with only a private IP — use this when you don't want runners reachable on a public IP (security policy, internal-only egress, or any setup where a public IP on the runner is undesirable).

Cirun provisions a Cloud NAT in your GCP project the first time you use this flag in a region, so your runners still have outbound access to GitHub, package registries, and the public internet. The NAT is reused by every subsequent runner in the same region.

```yml
    extra_config:
      enable_public_ip: false
```

#### Host maintenance behavior for GCP

When Google performs maintenance on the physical host, `e2` machine types live migrate and every other machine type is stopped, which fails any job running on the runner at that moment. Set `onHostMaintenance` to `MIGRATE` to keep the runner alive through a maintenance event.

```yml
    extra_config:
      scheduling:
        onHostMaintenance: MIGRATE
```

GCP does not allow `MIGRATE` on preemptible instances or on instances with a GPU attached, and rejects the instance request if you combine them.

### Azure Extra Configuration

#### Custom Disk Size for Azure

To customize the root volume size for runners spun up on Azure:

```yml
    extra_config:
      storageProfile:
        osDisk:
          diskSizeGB: 512
```

#### Enable public IP address for Azure

By default, Azure runners are provisioned without a public IP — outbound traffic to GitHub and package registries goes through Azure's default outbound. Set `enable_public_ip: true` to attach a static public IP to the runner, which you'll want when the workflow needs the VM to be reachable from outside Azure or you have a firewall allowlist that requires a stable source IP.

```yml
    extra_config:
      enable_public_ip: true
```

#### Ephemeral OS disk for Azure

To build the OS disk on the VM host's local disk (much faster disk writes). The VM size must have a local disk, for example `Standard_F4ads_v7`; `placement` is `NvmeDisk`, `ResourceDisk` or `CacheDisk`. Specialized images are not supported. A spot runner with an ephemeral OS disk is deleted, not deallocated, when Azure evicts it.

```yml
    extra_config:
      storageProfile:
        osDisk:
          diffDiskSettings:
            option: Local
            placement: NvmeDisk
```

See [Azure docs: Ephemeral OS disks](https://learn.microsoft.com/en-us/azure/virtual-machines/ephemeral-os-disks) for the sizes that support each placement.

#### Accelerated networking for Azure

To turn on accelerated networking for the runner's network interface:

```yml
    extra_config:
      networkProfile:
        networkInterfaceConfigurations:
          - properties:
              enableAcceleratedNetworking: true
```

#### Provision Windows runners from user data for Azure

cirun puts each Azure runner's provisioning script in the VM's user data. With `provision_via: user_data`, cirun does not send the script with Run Command: your Windows image runs it itself, for example from a scheduled task that starts at boot as `SYSTEM`, reads the user data from the instance metadata service (`http://169.254.169.254/metadata/instance/compute/userData?api-version=2021-01-01&format=text`, header `Metadata: true`), decodes it from base64 and runs it. The script starts while Windows is still booting, and the image needs no cirun API token.

```yml
    extra_config:
      provision_via: user_data
```

See [Azure docs: User data](https://learn.microsoft.com/en-us/azure/virtual-machines/user-data).

### Vast.ai Extra Configuration

#### Disk Space

Minimum disk space in GB for the Vast.ai instance:

```yml
    extra_config:
      disk_space: 30
```

#### Minimum RAM

Minimum RAM in GB for the Vast.ai instance:

```yml
    extra_config:
      min_ram: 8
```

#### VM Mode

Run the runner in a full VM instead of a Docker container:

```yml
    extra_config:
      vm: true
```

### General Extra Configuration

#### Custom Provisioning

This is used to control how the runner is provisioned, for example, you can create a custom image that runs
a custom startup script on the vm startup and then pull the runner provisioning script from cirun's API and run it,
instead of cirun just running the provisioning script on startup. This gives you more control over the
provisioning process and run custom scripts on the runner startup, before the runner is ready to run the workflows.

```yml
    extra_config:
      provision_via: pull_from_api
```

To pull the provisioning script from cirun's API, you need to set the `provision_via` to `pull_from_api` in your
`.cirun.yml` file and then you need to call the API in your startup script to get the provisioning script.

The API endpoint is `/api/runner-provision?runner_name=<runner_name>` and it returns the provisioning script.
You would need to call this API with cirun's API token in the header. The runner name is available in the
runner tags in the runner's metadata in the key "Name".

#### Interactive Runner on Windows

Cirun supports interactive runners on Windows for use cases such as:

- Desktop GUI-based testing
- QA workflows
- Workloads that require an active session

This will start the runner in an interactive desktop session (instead of a headless background service),
making it suitable for tools that require a GUI.

```yml
    extra_config:
      run_as: interactive
```

#### Custom Runner User on Windows

Specifies the Windows user account to run the GitHub Actions runner under.

```yml
    extra_config:
      runner_user: runner
```

#### Custom Runner Path on Windows

Overrides the default runner installation path on Windows.

```yml
    extra_config:
      runner_path: "C:\\r"
```

#### Job folder in RAM (Linux)

`workspace_tmpfs` puts the GitHub Actions job folder (the runner's `_work` folder, where checkouts and build outputs go) on a tmpfs in RAM. Docker's data and the rest of the disk are untouched.

```yml
    extra_config:
      workspace_tmpfs: true
      workspace_tmpfs_size: 8G   # optional, default 50% of RAM
```

- `workspace_tmpfs_size` takes a whole number with a `k`, `m` or `g` suffix (e.g. `8G`) or 1-99% of RAM (e.g. `50%`).
- Files that fill 2 MiB are backed by huge pages (`huge=within_size`); small files keep normal pages and use no extra memory.
- Supported on AWS, GCP and Azure, Linux runners only.
- A job folder in RAM counts against the machine's memory, and runners have no swap: leave room for the job itself.

#### Docker's data in RAM (Linux)

`docker_tmpfs` puts Docker's and containerd's state (`/var/lib/docker`, `/var/lib/containerd`: image layers, build cache and container filesystems) on a tmpfs in RAM.

```yml
    extra_config:
      docker_tmpfs: true
      docker_tmpfs_size: 8G   # optional, default 40% of RAM
```

- `docker_tmpfs_size` takes the same values as `workspace_tmpfs_size`.
- With both options sized as a share of RAM, together they may take at most 90% of it.
- Supported on AWS, GCP and Azure, Linux runners only.
- Large images or many layers fill RAM quickly: size it for your builds.

#### Transparent huge pages (Linux)

`transparent_hugepage` sets the kernel's transparent huge page mode before the runner starts. Unset, the image's own mode is kept (`madvise` on Ubuntu).

```yml
    extra_config:
      transparent_hugepage: always   # always, madvise or never
```

`always` backs large memory allocations with 2 MiB pages without the program asking for them, which speeds up memory-heavy work such as type checkers, compilers and builds. Supported on AWS, GCP and Azure, Linux runners only.

#### Environment Variables

Configure custom environment variables to be automatically set on all runners. This is useful for setting non-sensitive configuration values that your workflows need.

```yml
    extra_config:
      env_vars:
        NODE_ENV: production
        API_ENDPOINT: https://api.example.com
```

:::caution
**Do not use this for secrets or sensitive information.** Environment variables set via `env_vars` may be visible in logs and process lists. For secrets, use GitHub's encrypted secrets or other secure secret management solutions.
:::

:::note
These environment variables are set at the system level and will be available to all processes running on the runner, including your GitHub Actions workflows.
:::
