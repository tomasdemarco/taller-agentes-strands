"""Paso 4: varias herramientas. El agente arma su propio plan: cuenta, agrupa, consulta códigos y concluye.

Las herramientas están en comun/herramientas.py. Leelas: la docstring de cada una es su "manual" para el modelo.

Uso: python pasos/04_varias_herramientas/agente.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402

agente = Agent(model=modelo(), tools=TODAS, system_prompt=PROMPT_ANALISTA)

resultado = agente(
    "Hay una queja de que los rechazos 'emisor no disponible' subieron. ¿Hay algún patrón por marca o modo de "
    "ingreso? Decime qué combinación concentra el problema y qué porcentaje del total explica."
)
print("\n\n" + resumen(resultado))

print("\nHerramientas usadas, en orden:")
for mensaje in agente.messages:
    for bloque in mensaje["content"]:
        if "toolUse" in bloque:
            print(" -", bloque["toolUse"]["name"], bloque["toolUse"]["input"])
