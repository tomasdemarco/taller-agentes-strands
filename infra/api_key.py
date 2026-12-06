"""Crea o borra la API key de Bedrock del usuario del taller (boto3, porque AWS CLI viejos no aceptan vencimiento).

Uso:
  python infra/api_key.py crear --usuario workshop-bedrock-us-east-1 --dias 1 [--perfil sandbox]
  python infra/api_key.py borrar --usuario workshop-bedrock-us-east-1 [--perfil sandbox]
"""
import argparse

import boto3

SERVICIO = "bedrock.amazonaws.com"

p = argparse.ArgumentParser()
p.add_argument("accion", choices=["crear", "borrar"])
p.add_argument("--usuario", required=True)
p.add_argument("--dias", type=int, default=1)
p.add_argument("--perfil", default=None)
a = p.parse_args()

iam = boto3.Session(profile_name=a.perfil).client("iam")

if a.accion == "crear":
    c = iam.create_service_specific_credential(UserName=a.usuario, ServiceName=SERVICIO,
                                               CredentialAgeDays=a.dias)["ServiceSpecificCredential"]
    print(f"Id de la key: {c['ServiceSpecificCredentialId']} · vence: {c.get('ExpirationDate')}")
    print("\nPasale esto a los participantes (por un canal privado):\n")
    print(f'$env:AWS_BEARER_TOKEN_BEDROCK = "{c["ServiceCredentialSecret"]}"')
else:
    keys = iam.list_service_specific_credentials(UserName=a.usuario, ServiceName=SERVICIO)
    for c in keys["ServiceSpecificCredentials"]:
        iam.delete_service_specific_credential(UserName=a.usuario,
                                               ServiceSpecificCredentialId=c["ServiceSpecificCredentialId"])
        print("Key borrada:", c["ServiceSpecificCredentialId"])
