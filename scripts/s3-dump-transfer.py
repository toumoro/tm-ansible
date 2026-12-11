#!/usr/bin/env python3
"""Transfert du dump par le bucket S3 de transfert, pour les connexions SSH.

Par la session SSM, un fichier ne passe qu'à environ 0,7 Mo/s. Le serveur envoie donc le dump
dans le bucket par une URL présignée, comme le fait la connexion aws_ssm.

Usage (voir playbooks/general/run-export-db.yml) :
  s3-dump-transfer.py presign <bucket> <clé>           affiche l'URL d'envoi (1 heure au plus)
  s3-dump-transfer.py download <bucket> <clé> <dest>   télécharge l'objet
  s3-dump-transfer.py delete <bucket> <clé>            supprime l'objet
"""
import os
import sys

import boto3
from botocore.config import Config

action, bucket, key = sys.argv[1:4]
# Adressage « virtual » : l'URL présignée vise l'hôte régional <bucket>.s3.<région>.amazonaws.com,
# le même qu'avec aws_ssm (pare-feu des serveurs), et non l'hôte global.
s3 = boto3.client(
    "s3",
    region_name=os.environ.get("AWS_REGION"),
    config=Config(signature_version="s3v4", s3={"addressing_style": "virtual"}),
)

if action == "presign":
    print(s3.generate_presigned_url("put_object", Params={"Bucket": bucket, "Key": key}, ExpiresIn=3600))
elif action == "download":
    dest = sys.argv[4]
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    s3.download_file(bucket, key, dest)
elif action == "delete":
    s3.delete_object(Bucket=bucket, Key=key)
else:
    sys.exit(f"s3-dump-transfer: action inconnue : {action}")
