"""Paso 6: humano en el medio. El agente PROPONE, una persona aprueba o corrige, y código determinístico ESCRIBE.

El agente nunca tiene una herramienta para escribir: así un error del modelo no llega solo a producción.

Uso: python pasos/06_humano_en_el_medio/agente.py
"""
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from pydantic import BaseModel, Field  # noqa: E402
from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402


class ReglaAlerta(BaseModel):
    """Regla para alertar cuando se repite un patrón de rechazos."""
    nombre: str
    marca: str = Field(description="Marca a vigilar, o * para todas")
    modo_ingreso: str = Field(description="Modo de ingreso a vigilar, o * para todos")
    codigo_respuesta: str
    umbral_por_hora: int = Field(description="Cantidad de rechazos por hora que dispara la alerta")
    justificacion: str = Field(description="Qué datos respaldan la regla")


agente = Agent(model=modelo(), tools=TODAS, system_prompt=PROMPT_ANALISTA)
pedido = "Proponé una regla de alerta para el patrón de rechazos más preocupante que encuentres."

while True:
    resultado = agente(pedido, structured_output_model=ReglaAlerta)
    regla: ReglaAlerta = resultado.structured_output
    print("\n\nPropuesta:\n" + regla.model_dump_json(indent=2) + "\n" + resumen(resultado))

    opcion = input("\n[a]probar, [c]orregir, [o]mitir: ").strip(" \ufeff").lower()
    if opcion.startswith("a"):
        salida = RAIZ / "salida" / "reglas.json"
        salida.parent.mkdir(exist_ok=True)
        reglas = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else []
        reglas.append(regla.model_dump())
        salida.write_text(json.dumps(reglas, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Guardada en {salida.relative_to(RAIZ)} ({len(reglas)} reglas).")
        break
    if opcion.startswith("c"):
        # La corrección vuelve al MISMO agente: conserva la conversación y ajusta la propuesta.
        pedido = "Corregí la regla con esta indicación: " + input("¿Qué cambiarías? ")
        continue
    print("Omitida, no se guardó nada.")
    break
