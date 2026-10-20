"""Reglas que aplica el adquirente antes de consultar al emisor."""
from app import config
from app.modelos import Autorizacion

MENSAJES = {
    "00": "Aprobada",
    "05": "No honrar",
    "12": "Transacción inválida",
    "13": "Monto inválido",
    "51": "Fondos insuficientes",
    "54": "Tarjeta vencida",
    "91": "Emisor no disponible",
}


def validar(pedido: Autorizacion) -> str | None:
    """Devuelve un código de rechazo si el pedido no cumple las reglas, o None si está bien."""
    if pedido.moneda not in config.MONEDAS:
        return "12"
    if pedido.monto > 5_000_000:
        return "13"
    if pedido.producto == "debito" and pedido.cuotas != 1:
        return "12"  # débito siempre en un pago
    if pedido.cuotas not in config.CUOTAS_PERMITIDAS:
        return "12"
    return None
