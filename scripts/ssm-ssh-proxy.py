#!/usr/bin/env python3
"""ProxyCommand SSH vers un serveur on-premise (mi-*) par une session SSM.

Autorise la clé publique 60 secondes sur le serveur (Run Command), puis branche SSH sur
une session AWS-StartSSHSession. Ansible multiplexe ensuite toutes les tâches dans cette
connexion : une session facturée par exécution au lieu d'une par tâche.

Usage (voir inventory/ssm.ini) : ssm-ssh-proxy.py <instance-id> <user> <port> <clé.pub>
Adapté de https://github.com/qoomon/aws-ssm-ec2-proxy-command
"""
import json
import os
import re
import sys
import time

import boto3

instance_id, user, port, public_key_path = sys.argv[1:5]
with open(public_key_path) as f:
    public_key = f.read().strip()

# Ces valeurs sont insérées dans une commande exécutée par root sur le serveur.
if not re.fullmatch(r"[\w.-]+", user) or not re.fullmatch(r"[\w-]+ [A-Za-z0-9+/=]+( [\w@.-]+)?", public_key):
    sys.exit("ssm-ssh-proxy: utilisateur ou clé publique invalide")
key_blob = public_key.split()[1]

ssm = boto3.client("ssm", region_name=os.environ.get("AWS_REGION"))

command_id = ssm.send_command(
    InstanceIds=[instance_id],
    DocumentName="AWS-RunShellScript",
    Comment="tm-ansible: cle SSH temporaire (60 s)",
    Parameters={
        "commands": [
            f"cd ~{user} && mkdir -p .ssh && cd .ssh || exit 1",
            f"echo '{public_key}' >> authorized_keys",
            "sleep 60",
            # sed -i écrit dans un fichier temporaire unique : sans danger si deux exécutions se croisent
            f"sed -i '\\|{key_blob}|d' authorized_keys",
        ]
    },
)["Command"]["CommandId"]

# send_command est asynchrone : attendre que le serveur ait reçu la commande. InProgress ne garantit
# pas que la clé est déjà en place, et l'agent ne signale le début de l'exécution qu'à la fin de la
# commande : ansible_ssh_retries (inventory/ssm.ini) couvre ce cas.
for _ in range(30):
    time.sleep(1)
    try:
        status = ssm.get_command_invocation(CommandId=command_id, InstanceId=instance_id)["Status"]
    except ssm.exceptions.InvocationDoesNotExist:
        continue
    if status == "InProgress":
        break
    if status not in ("Pending", "Delayed"):
        sys.exit(f"ssm-ssh-proxy: ajout de la clé sur {instance_id} : {status}")
else:
    sys.exit(f"ssm-ssh-proxy: {instance_id} n'a pas exécuté la commande en 30 s")

request = {
    "Target": instance_id,
    "DocumentName": "AWS-StartSSHSession",
    "Parameters": {"portNumber": [port]},
}
response = ssm.start_session(**request)
# Même appel que l'AWS CLI ; stdin/stdout deviennent le transport SSH.
os.execvp(
    "session-manager-plugin",
    [
        "session-manager-plugin",
        json.dumps(response),
        ssm.meta.region_name,
        "StartSession",
        "",
        json.dumps(request),
        ssm.meta.endpoint_url,
    ],
)
