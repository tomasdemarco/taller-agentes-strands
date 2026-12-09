"""Paso 4: el agente también lee el código, el documento funcional y el historial de git de la API.

Uso: python pasos/04_codigo_y_funcional/flujo.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402

from comun import caso, prompts  # noqa: E402
from comun.informe import separar_secciones  # noqa: E402
from comun.modelo import modelo  # noqa: E402
from comun.salida import Corrida, mostrar_actividad  # noqa: E402
from comun.tools_log import buscar_autorizaciones, contar_autorizaciones, ver_despliegues  # noqa: E402
from comun.tools_repo import (  # noqa: E402  # NUEVO
    buscar_en_repo,
    leer_archivo,
    listar_archivos,
    ver_commit,
    ver_historial,
)

corrida = Corrida(4, "el agente también lee el código y el funcional")

analista = Agent(
    name="analista",
    model=modelo(),
    system_prompt=prompts.ROL + prompts.FORMATO_INFORME,
    tools=[buscar_autorizaciones, contar_autorizaciones, ver_despliegues,
           listar_archivos, leer_archivo, buscar_en_repo, ver_historial, ver_commit],  # NUEVO: el repo de la API
    hooks=[mostrar_actividad("analista")],
    callback_handler=None,
)

resultado = analista("Atendé este reclamo:\n\n" + caso.reclamo())
corrida.sumar(resultado)
corrida.terminar(separar_secciones(str(resultado)))
