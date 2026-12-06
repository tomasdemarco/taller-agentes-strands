"""Paso 6: humano en el medio. El agente PROPONE, una persona aprueba o corrige, y código determinístico ESCRIBE.

El agente nunca tiene una herramienta para escribir: así un error del modelo no llega solo a producción.

Uso: python pasos/06_humano_en_el_medio/agente.py
"""
import json
import pathlib
import sys
from typing import Literal

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from pydantic import BaseModel, Field  # noqa: E402
from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402


class Ticket(BaseModel):
    """Ticket para el equipo de soporte de terminales."""
    comercio: str
    terminal: str = Field(description="Id de la terminal, por ejemplo C001-T1")
    problema: str = Field(description="Qué falla, en una línea")
    desde: str = Field(description="Primer día con el problema, AAAA-MM-DD")
    rechazos: int = Field(description="Cantidad de transacciones rechazadas por este problema")
    accion: str = Field(description="Qué tiene que hacer soporte")
    prioridad: Literal["baja", "media", "alta"]
    justificacion: str = Field(description="Qué datos respaldan el ticket")


agente = Agent(model=modelo(), tools=TODAS, system_prompt=PROMPT_ANALISTA)
pedido = "Si hay alguna terminal con rechazos anormales, prepará un ticket para soporte de terminales."

while True:
    resultado = agente(pedido, structured_output_model=Ticket)
    ticket: Ticket = resultado.structured_output
    print("\n\nPropuesta:\n" + ticket.model_dump_json(indent=2) + "\n" + resumen(resultado))

    opcion = input("\n[a]probar, [c]orregir, [o]mitir: ").strip(" \ufeff").lower()
    if opcion.startswith("a"):
        salida = RAIZ / "salida" / "tickets.json"
        salida.parent.mkdir(exist_ok=True)
        tickets = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else []
        tickets.append(ticket.model_dump())
        salida.write_text(json.dumps(tickets, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Guardado en {salida.relative_to(RAIZ)} ({len(tickets)} tickets).")
        break
    if opcion.startswith("c"):
        # La corrección vuelve al MISMO agente: conserva la conversación y ajusta la propuesta.
        pedido = "Corregí el ticket con esta indicación: " + input("¿Qué cambiarías? ")
        continue
    print("Omitido, no se guardó nada.")
    break
