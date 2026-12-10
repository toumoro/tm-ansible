# Use an official Ansible image as a parent image
# ANSIBLE_TAG is the serversideup/ansible tag to build from. The Docker workflow publishes two variants:
# - `latest`: this default, the current Ansible release. It requires Python 3.9 or newer on the servers.
# - `python38`: Ansible 12 (ansible-core 2.19), the last release that supports Python 3.8 on the servers (RHEL 7).
ARG ANSIBLE_TAG=latest
FROM --platform=linux/amd64 serversideup/ansible:${ANSIBLE_TAG}

# Install dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    wget \
    ca-certificates \
    unzip \
    curl && \
    rm -rf /var/lib/apt/lists/*

# Install AWS CLI and Session Manager Plugin
RUN pip install boto3 botocore && \
    ansible-galaxy collection install amazon.aws && \
    ansible-galaxy collection install community.aws --upgrade

# Download and install SSM Agent
RUN wget https://s3.amazonaws.com/ec2-downloads-windows/SSMAgent/latest/debian_amd64/amazon-ssm-agent.deb && \
    dpkg -i amazon-ssm-agent.deb && \
    rm amazon-ssm-agent.deb

# Download and install Session Manager Plugin
RUN wget https://s3.amazonaws.com/session-manager-downloads/plugin/latest/ubuntu_64bit/session-manager-plugin.deb && \
    dpkg -i session-manager-plugin.deb && \
    rm session-manager-plugin.deb

# Force Ansible config usage
ENV ANSIBLE_CONFIG=/ansible/ansible.cfg

# Set the working directory
WORKDIR /ansible

# Copy the rest of the application
COPY . /ansible/
