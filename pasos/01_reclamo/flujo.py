"""Paso 1: un agente que lee el reclamo.

Uso: python pasos/01_reclamo/flujo.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402

from comun import caso, prompts  # noqa: E402
from comun.informe import separar_secciones  # noqa: E402
from comun.modelo import modelo  # noqa: E402
from comun.salida import Corrida, mostrar_actividad  # noqa: E402

corrida = Corrida(1, "un agente que lee el reclamo")

analista = Agent(
    name="analista",
    model=modelo(),
    system_prompt=prompts.ROL + prompts.FORMATO_INFORME,
    hooks=[mostrar_actividad("analista")],
    callback_handler=None,
)

resultado = analista("Atendé este reclamo:\n\n" + caso.reclamo())
corrida.sumar(resultado)
corrida.terminar(separar_secciones(str(resultado)))
