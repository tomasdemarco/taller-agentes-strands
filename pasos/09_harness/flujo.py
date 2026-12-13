"""Paso 9: harness. Un solo agente que decide cómo delegar, en lugar del grafo fijo de los pasos 5 a 7.

strands-harness arma un Agent con piezas ya resueltas: subagentes, gestión de contexto, caché, shell, archivos,
memoria y skills. Prendemos solo dos:
- subagent: el agente puede delegar una sub-investigación a un agente hijo con contexto limpio, y recibe solo la
  conclusión (no todo lo que el hijo leyó).
- context_manager="auto": recorta y archiva contexto cuando crece.
Y apagamos el resto (shell, archivos, memoria, sesión, skills): cada pieza prendida es un permiso más para el modelo.

Al final compara con el paso 7 (mismo caso, mismas herramientas, con grafo): medí antes de elegir.

Uso: python pasos/09_harness/flujo.py
"""
import contextlib
import io
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from strands_harness import create_harness  # noqa: E402  # NUEVO

from comun import caso, mcp_repo, prompts  # noqa: E402
from comun.informe import Informe, a_secciones  # noqa: E402
from comun.modelo import modelo  # noqa: E402
from comun.salida import FIN, GRIS, Corrida, mostrar_actividad  # noqa: E402
from comun.tools_log import buscar_autorizaciones, contar_autorizaciones, ver_despliegues  # noqa: E402

corrida = Corrida(9, "un agente con harness que delega en subagentes")

PLAN = (
    "\nTenés tres frentes para investigar: datos de producción (log y despliegues), código (historial, diffs y "
    "probar_venta) y documento funcional. Delegá cada frente en un subagente con una tarea concreta y pedile que "
    "devuelva solo los hallazgos con sus datos. Con lo que te devuelvan, armá el informe. Las pruebas para replicar "
    "y dar el OK tienen que salir de probar_venta: crédito en 11, 12 y 13 cuotas, débito en 3 cuotas y moneda EUR."
)

agente = create_harness(  # NUEVO: en lugar de armar el grafo a mano
    model=modelo(cache=True), system_prompt=prompts.ROL + PLAN,
    tools=[buscar_autorizaciones, contar_autorizaciones, ver_despliegues, mcp_repo.cliente()],
    builtin_tools=["subagent"], context_manager="auto", caching=False,  # la caché ya está en modelo(cache=True)
    background_tasks=False,  # NUEVO: el padre espera a cada subagente en vez de consultar en bucle si terminó
    session=False, memory=False, skills=False, callback_handler=None, hooks=[mostrar_actividad("harness")],
)

# Los subagentes escriben en paralelo y el texto se mezcla: los silenciamos y mostramos solo lo que delega el padre.
with contextlib.redirect_stdout(io.StringIO()) as ruido:
    resultado = agente("Reclamo a investigar:\n\n" + caso.reclamo(), structured_output_model=Informe)
print("".join(m + "\n" for m in re.findall(r"\x1b\[90m  \[harness\].*?\x1b\[0m", ruido.getvalue())), end="")
corrida.sumar(resultado)

delegaciones = [b["toolUse"]["input"] for m in agente.messages for b in m["content"]
                if "toolUse" in b and b["toolUse"]["name"] == "subagent"]
print(f"\nDelegó {len(delegaciones)} veces:")
for d in delegaciones:
    print(f"{GRIS}  - {str(d.get('task') or d.get('prompt') or d)[:140]}{FIN}")

informe: Informe = resultado.structured_output
corrida.terminar(a_secciones(informe))

anterior = RAIZ / "salida" / "paso_07.json"
if anterior.exists():  # NUEVO: la comparación que conviene hacer antes de quedarse con una arquitectura
    p7, p9 = json.loads(anterior.read_text(encoding="utf-8")), json.loads(
        (RAIZ / "salida" / "paso_09.json").read_text(encoding="utf-8"))
    print(f"\nPaso 7 (grafo):   {p7['tokens']:>7,} tokens · US$ {p7['usd']:.4f} · {p7['segundos']:.0f} s")
    print(f"Paso 9 (harness): {p9['tokens']:>7,} tokens · US$ {p9['usd']:.4f} · {p9['segundos']:.0f} s")
