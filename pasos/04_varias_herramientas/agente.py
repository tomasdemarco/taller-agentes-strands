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
    "Comercial dice que un comercio se quejó por rechazos en noviembre, pero no saben cuál. Buscá si hay rechazos "
    "que sean problema nuestro (terminal o configuración) y no del emisor: qué comercio, qué terminal, qué tipo de "
    "transacción y desde qué día."
)
print("\n\n" + resumen(resultado))

print("\nHerramientas usadas, en orden:")
for mensaje in agente.messages:
    for bloque in mensaje["content"]:
        if "toolUse" in bloque:
            print(" -", bloque["toolUse"]["name"], bloque["toolUse"]["input"])
