"""Paso 3: el agente cuenta con código y ve los despliegues.

Uso: python pasos/03_contar_y_despliegues/flujo.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402

from comun import caso, prompts  # noqa: E402
from comun.informe import separar_secciones  # noqa: E402
from comun.modelo import modelo  # noqa: E402
from comun.salida import Corrida, mostrar_actividad  # noqa: E402
from comun.tools_log import buscar_autorizaciones, contar_autorizaciones, ver_despliegues  # noqa: E402  # NUEVO

corrida = Corrida(3, "el agente cuenta con código y ve los despliegues")

analista = Agent(
    name="analista",
    model=modelo(),
    system_prompt=prompts.ROL + prompts.FORMATO_INFORME,
    tools=[buscar_autorizaciones, contar_autorizaciones, ver_despliegues],  # NUEVO: conteos y despliegues
    hooks=[mostrar_actividad("analista")],
    callback_handler=None,
)

resultado = analista("Atendé este reclamo:\n\n" + caso.reclamo())
corrida.sumar(resultado)
corrida.terminar(separar_secciones(str(resultado)))
