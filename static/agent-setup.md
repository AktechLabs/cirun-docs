Set up cirun for this repository.

cirun runs GitHub Actions jobs on machines in my own cloud account (AWS, Google Cloud, Azure, Oracle, DigitalOcean, OpenStack or Vast.ai) or on my own hardware, and deletes each machine when its job finishes. Documentation: https://docs.cirun.io

Steps only I can do. Ask me to do them and wait until I confirm:

1. Sign in at https://cirun.io with GitHub, open the dashboard, install the cirun GitHub App on this repository and activate the repository. Guide: https://docs.cirun.io/quickstart
2. Connect where the runners will run:
   - A cloud: in the dashboard, open Cloud and add credentials for the cloud I choose. Each cloud's page lists the permissions it needs: https://docs.cirun.io/cloud/
   - My own machine (a Mac mini, a Linux box, a Proxmox VM, a rented server): install cirun-agent on it. Guide: https://docs.cirun.io/on-prem
   Never ask me to paste cloud keys, API tokens or other secrets into this chat or into the repository.

What you do in the repository:

3. Read the workflows in .github/workflows and ask me which jobs should move to cirun, on which cloud, and what each needs (CPUs, memory, disk, GPU, Arm, Windows or macOS), unless the repository already makes it clear.
4. For a plain Linux machine on AWS, Google Cloud or Azure, change the job's runs-on to a one-line label. No config file is needed:

   runs-on: "cirun/aws/t3.large--${{ github.run_id }}"

   Format, disk size, spot and fallback instance types: https://docs.cirun.io/reference/one-line
5. For anything else (another cloud, GPUs, a custom image, a region, Windows, macOS, my own hardware), add a file named .cirun.yml (it starts with a dot) at the repository root, and point runs-on at a label defined in it:

   runners:
     - name: "linux-runner"
       cloud: "aws"
       instance_type: "t3.large"
       machine_image: "<an AMI ID for the region>"
       region: "<the region>"
       labels:
         - "cirun-linux-runner"

   runs-on: "cirun-linux-runner--${{ github.run_id }}"

   Labels must start with "cirun-". Every key is documented at https://docs.cirun.io/reference/yaml and there are examples for each cloud at https://docs.cirun.io/reference/examples
6. Keep the --${{ github.run_id }} suffix on every cirun label, so each job gets its own runner: https://docs.cirun.io/reference/unique-runner-labels
7. Change only the runs-on lines of the jobs I chose and leave their steps alone. Check https://docs.cirun.io/reference/gotchas before you finish.
8. Show me the diff. Then tell me to push the branch and watch the job start on a machine in my own account. If a job stays queued, look at the cirun check run on the commit: it says what is wrong.
