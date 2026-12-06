"""Paso 7: dos agentes. Un analista investiga y un revisor, con otro prompt y SIN herramientas, lo audita.

Dos formas de combinarlos:
A. En cadena, desde código: la salida de uno es la entrada del otro. Vos controlás el orden.
B. Como herramienta: el revisor se le da al analista con as_tool() y el analista decide cuándo consultarlo.

Uso: python pasos/07_dos_agentes/agente.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402

PROMPT_REVISOR = (
    "Sos un revisor exigente de análisis de operaciones de un adquirente. Recibís un informe y marcás: "
    "afirmaciones sin un número que las "
    "respalde, porcentajes mal calculados y conclusiones que no se siguen de los datos. Si está bien, decilo en una "
    "línea. Respondés en español rioplatense, en viñetas cortas."
)
PREGUNTA = "¿Qué comercio tiene la peor tasa de aprobación, por qué, y es un problema nuestro o del emisor?"

print("=== A. En cadena ===\n")
analista = Agent(name="analista", model=modelo(), tools=TODAS, system_prompt=PROMPT_ANALISTA)
informe = analista(PREGUNTA)
revisor = Agent(name="revisor", model=modelo(), system_prompt=PROMPT_REVISOR)
revision = revisor(f"Revisá este informe.\n\nPregunta original: {PREGUNTA}\n\nInforme:\n{informe}")
print("\n\n" + resumen(informe) + " analista")
print(resumen(revision) + " revisor")

print("\n=== B. El revisor como herramienta ===\n")
revisor_tool = Agent(name="revisor", model=modelo(), system_prompt=PROMPT_REVISOR,
                     description="Revisa un borrador de informe y marca errores. Pasale el borrador completo.",
                     callback_handler=None).as_tool()
analista_b = Agent(model=modelo(), tools=[*TODAS, revisor_tool],
                   system_prompt=PROMPT_ANALISTA + " Antes de responder, pasale tu borrador al revisor y corregí "
                                                   "lo que marque.")
final = analista_b(PREGUNTA)
print("\n\n" + resumen(final) + " (incluye al revisor)")
