"""Paso 3: salida estructurada. En vez de texto libre, el agente devuelve un objeto pydantic validado.

Así el resultado lo puede usar código normal (guardar, comparar, abrir un ticket) sin parsear texto.

Uso: python pasos/03_salida_estructurada/agente.py
"""
import pathlib
import sys
from typing import Literal

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from pydantic import BaseModel, Field  # noqa: E402
from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, buscar_transacciones, contar_transacciones  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402


class Hallazgo(BaseModel):
    """Un hallazgo sobre un comercio, con la evidencia que lo respalda."""
    titulo: str = Field(description="Una línea, qué se encontró")
    comercio: str
    terminal: str = Field(description="Terminal más afectada, o 'todas' si no hay una en particular")
    total_rechazos: int = Field(description="Rechazos que respaldan el hallazgo")
    codigo_mas_frecuente: str = Field(description="Código de respuesta más frecuente entre esos rechazos")
    origen: Literal["emisor", "terminal", "comercio", "no se sabe"] = Field(
        description="Dónde está el problema: el emisor de la tarjeta, la terminal o el comercio")
    severidad: Literal["baja", "media", "alta"]
    accion: str = Field(description="Qué hacemos como adquirente")


agente = Agent(model=modelo(), tools=[buscar_transacciones, contar_transacciones], system_prompt=PROMPT_ANALISTA)

resultado = agente(
    "Analizá los rechazos de Estación Ruta 8: por terminal y por código de respuesta. Armá un hallazgo.",
    structured_output_model=Hallazgo,
)

hallazgo: Hallazgo = resultado.structured_output
print("\n")
print(hallazgo.model_dump_json(indent=2))
print(resumen(resultado))

# El objeto ya está validado: si el modelo devuelve algo que no cumple el esquema, Strands le pide que lo corrija.
if hallazgo.origen == "terminal" and hallazgo.severidad == "alta":
    print(f"→ esto abriría un ticket a soporte de terminales para {hallazgo.terminal}")
