"""Simulación de la consulta al emisor de la tarjeta.

En producción esto es una llamada por red al autorizador de la marca. Acá es determinístico:
la misma tarjeta y el mismo monto dan siempre la misma respuesta.
"""
import hashlib

from app import config


def demora_ms(bin_tarjeta: str, monto: float) -> int:
    """Cuánto tarda el emisor en responder. Los emisores de Amex (BIN 34 y 37) son más lentos."""
    h = int(hashlib.sha256(f"{bin_tarjeta}:{monto:.2f}".encode()).hexdigest(), 16) % 1000
    return 300 + (h * 13) % 1500 + (900 if bin_tarjeta[:2] in ("34", "37") else 0)


def consultar(bin_tarjeta: str, monto: float, timeout_ms: int = config.TIMEOUT_EMISOR_MS) -> str:
    """Devuelve el código de respuesta del emisor."""
    if demora_ms(bin_tarjeta, monto) > timeout_ms:
        return "91"  # emisor no disponible: no respondió a tiempo
    h = int(hashlib.sha256(f"{monto:.2f}:{bin_tarjeta}".encode()).hexdigest(), 16) % 1000
    if h < 50:
        return "51"  # fondos insuficientes
    if h < 80:
        return "05"  # no honrar
    if h < 90:
        return "54"  # tarjeta vencida
    return "00"
