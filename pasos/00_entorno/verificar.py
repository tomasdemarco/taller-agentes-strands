"""Paso 0: verificar que tu máquina llega a Bedrock con la credencial del taller.

Uso: python pasos/00_entorno/verificar.py
"""
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from comun.modelo import MODELO, REGION, modelo  # noqa: E402

print("Python", sys.version.split()[0])
cred = ("API key de Bedrock (AWS_BEARER_TOKEN_BEDROCK)" if os.environ.get("AWS_BEARER_TOKEN_BEDROCK")
        else f"perfil de AWS ({os.environ.get('AWS_PROFILE') or 'default'})")
print(f"Credencial: {cred} · región {REGION} · modelo {MODELO}")

try:
    respuesta = modelo().client.converse(
        modelId=MODELO, messages=[{"role": "user", "content": [{"text": "Respondé solo: listo"}]}],
        inferenceConfig={"maxTokens": 10})
    print("Bedrock responde:", respuesta["output"]["message"]["content"][0]["text"])
    print("Todo bien: podés seguir con el paso 1.")
except Exception as e:  # noqa: BLE001 — se muestra tal cual para diagnosticar
    print("No pude llamar a Bedrock:", e)
    print("Revisá la credencial (README, sección 'Acceso a Bedrock').")
    sys.exit(1)
