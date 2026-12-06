"""Paso 8: harness. strands-harness arma un Agent con piezas ya resueltas: gestión de contexto, caché,
subagentes, shell, edición de archivos, memoria y skills. Se prende solo lo que hace falta.

Acá prendemos únicamente:
- subagent: el agente puede delegar una sub-investigación a un agente hijo con contexto limpio, y recibe solo
  la conclusión (no todo lo que el hijo leyó).
- context_manager="auto": recorta y resume el contexto cuando crece.
Y apagamos lo que no necesitamos (shell, web, archivos, memoria, sesión, skills): menos permisos, menos riesgo.

Uso: python pasos/08_harness/agente.py
"""
import contextlib
import io
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402
from strands_harness import create_harness  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402

PREGUNTA = ("Hacé un diagnóstico de los 4 comercios con más transacciones: tasa de aprobación, código de "
            "rechazo dominante y si alguna terminal anda peor que las otras. Cerrá con las dos acciones más urgentes.")
PISTA = (" Para analizar cada comercio en detalle, delegá en un subagente con una pregunta concreta y pedile que "
         "devuelva solo los números y la conclusión.")

print("=== Agent común ===")
comun = Agent(model=modelo(cache=True), tools=TODAS, system_prompt=PROMPT_ANALISTA, callback_handler=None)
r1 = comun(PREGUNTA)
print(str(r1)[:1500])
print(resumen(r1))

print("\n=== Harness con subagentes ===")
harness = create_harness(
    model=modelo(cache=True), tools=TODAS, system_prompt=PROMPT_ANALISTA + PISTA,
    builtin_tools=["subagent"], context_manager="auto", caching=False,  # la caché ya está en modelo(cache=True)
    session=False, memory=False, skills=False, callback_handler=None,
)
# Los subagentes imprimen en paralelo y se mezcla el texto: lo silenciamos y mostramos solo el resultado.
with contextlib.redirect_stdout(io.StringIO()):
    r2 = harness(PREGUNTA)
print(str(r2)[:1500])
print(resumen(r2), "(incluye a los subagentes)")
subagentes = [b["toolUse"]["input"] for m in harness.messages for b in m["content"]
              if "toolUse" in b and b["toolUse"]["name"] == "subagent"]
print(f"\nDelegó {len(subagentes)} veces:")
for s in subagentes:
    print(" -", str(s.get("task") or s)[:120])

print("\nHerramientas del harness:", sorted(harness.tool_names))
