"""Configuración del servicio de autorizaciones."""

VERSION = "1.4.1"

# Cuotas que aceptamos en ventas con crédito.
CUOTAS_PERMITIDAS = (1, 3, 6, 12)

# Tiempo máximo de espera de la respuesta del emisor, en milisegundos.
TIMEOUT_EMISOR_MS = 2000

MONEDAS = ("ARS", "USD")
