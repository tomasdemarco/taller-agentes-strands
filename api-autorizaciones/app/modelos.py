"""Pedido y respuesta de una autorización."""
from typing import Literal

from pydantic import BaseModel, Field


class Autorizacion(BaseModel):
    comercio_id: str = Field(examples=["C007"])
    terminal_id: str = Field(examples=["C007-T1"])
    marca: Literal["visa", "mastercard", "amex"]
    producto: Literal["credito", "debito"]
    bin: str = Field(min_length=6, max_length=6, description="Primeros 6 dígitos de la tarjeta")
    monto: float = Field(gt=0)
    moneda: str = "ARS"
    cuotas: int = 1
    modo_ingreso: Literal["chip", "contactless", "qr", "ecommerce", "manual"]


class Respuesta(BaseModel):
    codigo_respuesta: str = Field(description="Código ISO 8583 (campo 39)")
    aprobada: bool
    mensaje: str
