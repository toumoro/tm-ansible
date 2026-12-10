# Toumoro Ansible Playbook Repository

This private repository contains Ansible playbooks used to by Toumoro team.

## Overview

These playbooks automate tasks such as:

- Installing Docker and dependencies
- Retrieving environment variables from AWS SSM Parameter Store
- Pulling Solr Docker image
- Configuring memory and Solr options
- Mounting EBS volumes
- Starting Solr containers

## How to release
| Commit Message Format | Release Type Triggered | Version Change Example |
| :--- | :--- | :--- |
| `fix: fix a bug with the login button` | **Patch Release** | `1.0.0` → `1.0.1` |
| `feat: add a new dashboard view` | **Minor Release** | `1.0.0` → `1.1.0` |
| `feat!: change API response structure`<br>*(Note the `!` or adding `BREAKING CHANGE:` in the footer)* | **Major Release** | `1.0.0` → `2.0.0` |

## Requirements

- Ansible >= 2.10
- Servers: Python 3.9 or newer, or Python 3.8 with the `python38` image. The Docker image is published in two variants, built from the same playbooks:

  | Tag | Ansible | Python on the servers |
  |---|---|---|
  | `latest`, `vX.Y.Z` | current release | 3.9 or newer |
  | `python38`, `vX.Y.Z-python38` | 12 (ansible-core 2.19) | 3.8 or newer |

  In `tm-workflows`, a repository selects the second one with the GitHub variable `TM_ANSIBLE_IMAGE_TAG=python38`.
- On-premise servers (`mi-*`): `sshd` must accept public-key logins for the user in `SERVER_USERNAME`, who needs passwordless `sudo` (`ssm-user` is used when the variable is empty). Ansible reaches them over SSH inside a single SSM session (see `scripts/ssm-ssh-proxy.py`); EC2 instances keep the `aws_ssm` connection.

## 🚀 Usage

### 1. Run playbook against a target host:

```bash
ansible-playbook -i 'i-000000000000' playbooks/docker-deploy.yml
```

### 2. Setup built-in module that gathers facts about remote hosts

```bash
ansible all -i inventory.ini -m setup
```
