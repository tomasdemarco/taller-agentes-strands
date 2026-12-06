"""Herramientas del analista de pagos, compartidas desde el paso 4.

Cada herramienta devuelve JSON chico: totales y agregados, no las 500 filas.
Devolver poco es la forma más barata de cuidar el contexto (ver paso 5).
"""
from __future__ import annotations

import json

from strands import tool

from comun import datos


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)


@tool
def buscar_transacciones(marca: str = "", modo_ingreso: str = "", codigo_respuesta: str = "", comercio: str = "",
                         limite: int = 10) -> str:
    """Busca transacciones de pago y devuelve el total y algunos ejemplos. Los filtros vacíos no filtran.

    Args:
        marca: visa, mastercard, amex o cabal.
        modo_ingreso: chip, contactless, ecommerce, qr o manual.
        codigo_respuesta: código ISO de dos dígitos, por ejemplo "00" o "91".
        comercio: nombre exacto del comercio.
        limite: cuántos ejemplos devolver (máximo 20).
    """
    filas = datos.filtrar(marca=marca, modo_ingreso=modo_ingreso, codigo_respuesta=codigo_respuesta, comercio=comercio)
    return _json({"total": len(filas), "ejemplos": filas[:max(1, min(limite, 20))]})


@tool
def contar_transacciones(agrupar_por: str, marca: str = "", modo_ingreso: str = "", codigo_respuesta: str = "",
                         aprobada: str = "") -> str:
    """Cuenta transacciones agrupadas por un campo, con filtros opcionales. Sirve para buscar patrones.

    Args:
        agrupar_por: marca, producto, modo_ingreso, rubro, comercio, codigo_respuesta, aprobada o cuotas.
        marca: filtro opcional por marca.
        modo_ingreso: filtro opcional por modo de ingreso.
        codigo_respuesta: filtro opcional por código de respuesta.
        aprobada: "si" o "no", filtro opcional.
    """
    if agrupar_por not in datos.CAMPOS:
        return _json({"error": f"campo inválido, usá uno de {list(datos.CAMPOS)}"})
    filas = datos.filtrar(marca=marca, modo_ingreso=modo_ingreso, codigo_respuesta=codigo_respuesta, aprobada=aprobada)
    return _json({"total": len(filas), "conteo": datos.contar_por(agrupar_por, filas)})


@tool
def describir_codigo(codigo_respuesta: str) -> str:
    """Devuelve qué significa un código de respuesta ISO 8583 (por ejemplo "51" o "91").

    Args:
        codigo_respuesta: código de dos dígitos.
    """
    return _json({"codigo": codigo_respuesta, "significado": datos.CODIGOS.get(codigo_respuesta, "desconocido")})


@tool
def resumen_comercio(comercio: str) -> str:
    """Resumen de un comercio: cantidad, tasa de aprobación, monto total y rechazos por código.

    Args:
        comercio: nombre exacto del comercio.
    """
    filas = datos.filtrar(comercio=comercio)
    if not filas:
        comercios = sorted({t["comercio"] for t in datos.transacciones()})
        return _json({"error": "comercio no encontrado", "comercios": comercios})
    aprobadas = [t for t in filas if t["aprobada"] == "si"]
    return _json({
        "comercio": comercio, "rubro": filas[0]["rubro"], "cantidad": len(filas),
        "tasa_aprobacion": round(len(aprobadas) / len(filas), 3),
        "monto_aprobado": round(sum(t["monto"] for t in aprobadas), 2),
        "rechazos_por_codigo": datos.contar_por("codigo_respuesta", [t for t in filas if t["aprobada"] == "no"]),
    })


TODAS = [buscar_transacciones, contar_transacciones, describir_codigo, resumen_comercio]

PROMPT_ANALISTA = (
    "Sos un analista de pagos con tarjeta. Respondés con datos de las herramientas, nunca inventes números. "
    "Para buscar patrones usá contar_transacciones con filtros y agrupaciones, en vez de traer transacciones sueltas. "
    "Respondés en español rioplatense, en pocas líneas."
)
