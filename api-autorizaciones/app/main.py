"""API de autorizaciones (ficticia). Recibe una venta con tarjeta y responde si se aprueba.

Uso: uvicorn app.main:app --port 8001   (desde la carpeta api-autorizaciones)
"""
import logging

from fastapi import FastAPI

from app import config, emisor, reglas
from app.modelos import Autorizacion, Respuesta

log = logging.getLogger("autorizaciones")
app = FastAPI(title="API de autorizaciones", version=config.VERSION)


@app.get("/salud")
def salud() -> dict:
    return {"estado": "ok", "version": config.VERSION}


@app.post("/autorizaciones", response_model=Respuesta)
def autorizar(pedido: Autorizacion) -> Respuesta:
    codigo = reglas.validar(pedido) or emisor.consultar(pedido.bin, pedido.monto)
    log.info("autorizacion comercio=%s terminal=%s cuotas=%s codigo=%s",
             pedido.comercio_id, pedido.terminal_id, pedido.cuotas, codigo)
    return Respuesta(codigo_respuesta=codigo, aprobada=codigo == "00", mensaje=reglas.MENSAJES.get(codigo, "Rechazada"))
