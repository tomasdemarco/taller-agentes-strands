"""Paso 3: salida estructurada. En vez de texto libre, el agente devuelve un objeto pydantic validado.

Así el resultado lo puede usar código normal (guardar, comparar, mostrar en una tabla) sin parsear texto.

Uso: python pasos/03_salida_estructurada/agente.py
"""
import pathlib
import sys
from typing import Literal

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from pydantic import BaseModel, Field  # noqa: E402
from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, buscar_transacciones  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402


class Hallazgo(BaseModel):
    """Un hallazgo sobre las transacciones, con la evidencia que lo respalda."""
    titulo: str = Field(description="Una línea, qué se encontró")
    marca: str
    total_rechazos: int = Field(description="Cantidad de transacciones rechazadas que respaldan el hallazgo")
    codigo_mas_frecuente: str = Field(description="Código de respuesta más frecuente entre los rechazos")
    severidad: Literal["baja", "media", "alta"]
    recomendacion: str


agente = Agent(model=modelo(), tools=[buscar_transacciones], system_prompt=PROMPT_ANALISTA)

resultado = agente(
    "Analizá los rechazos de Cabal: buscá cuántas hay con cada código de respuesta (91, 51, 05, 14, 54) "
    "y armá un hallazgo.",
    structured_output_model=Hallazgo,
)

hallazgo: Hallazgo = resultado.structured_output
print("\n")
print(hallazgo.model_dump_json(indent=2))
print(resumen(resultado))

# El objeto ya está validado: si el modelo devuelve algo que no cumple el esquema, Strands le pide que lo corrija.
if hallazgo.severidad == "alta":
    print("→ esto iría a una alerta")
