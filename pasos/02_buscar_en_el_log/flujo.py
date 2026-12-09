"""Paso 2: el agente puede buscar en el log de producción.

Uso: python pasos/02_buscar_en_el_log/flujo.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402

from comun import caso, prompts  # noqa: E402
from comun.informe import separar_secciones  # noqa: E402
from comun.modelo import modelo  # noqa: E402
from comun.salida import Corrida, mostrar_actividad  # noqa: E402
from comun.tools_log import buscar_autorizaciones  # noqa: E402  # NUEVO

corrida = Corrida(2, "el agente busca en el log")

analista = Agent(
    name="analista",
    model=modelo(),
    system_prompt=prompts.ROL + prompts.FORMATO_INFORME,
    tools=[buscar_autorizaciones],  # NUEVO: una tool para consultar el log
    hooks=[mostrar_actividad("analista")],
    callback_handler=None,
)

resultado = analista("Atendé este reclamo:\n\n" + caso.reclamo())
corrida.sumar(resultado)
corrida.terminar(separar_secciones(str(resultado)))
