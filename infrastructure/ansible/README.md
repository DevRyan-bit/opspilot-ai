# Ansible (Local Example)

`playbook.yml` provides a local prerequisite check playbook. It runs against `localhost` and does not modify system state by default.

## Usage
```bash
cd infrastructure/ansible
ansible-playbook playbook.yml
```
Enable optional tasks only when you explicitly intend to make changes. Extend with roles for configuring Docker hosts, deploying compose stacks, or managing local Kubernetes tooling as needed.
