"""Herramientas del analista de adquirencia, compartidas desde el paso 4.

Cada herramienta devuelve JSON chico: totales y agregados, no las 600 filas.
Devolver poco es la forma más barata de cuidar el contexto (ver paso 5).
"""
from __future__ import annotations

import json

from strands import tool

from comun import datos


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)


@tool
def buscar_transacciones(comercio: str = "", terminal: str = "", modo_ingreso: str = "", codigo_respuesta: str = "",
                         dia: str = "", limite: int = 10) -> str:
    """Busca transacciones y devuelve el total y algunos ejemplos. Los filtros vacíos no filtran.

    Args:
        comercio: nombre exacto del comercio.
        terminal: id de la terminal, por ejemplo "C001-T1".
        modo_ingreso: chip, contactless, qr, ecommerce o manual.
        codigo_respuesta: código ISO de dos dígitos, por ejemplo "00" o "51".
        dia: fecha en formato AAAA-MM-DD.
        limite: cuántos ejemplos devolver (máximo 20).
    """
    filas = datos.filtrar(comercio=comercio, terminal=terminal, modo_ingreso=modo_ingreso,
                          codigo_respuesta=codigo_respuesta, dia=dia)
    return _json({"total": len(filas), "ejemplos": filas[:max(1, min(limite, 20))]})


@tool
def contar_transacciones(agrupar_por: str, comercio: str = "", terminal: str = "", modo_ingreso: str = "",
                         codigo_respuesta: str = "", aprobada: str = "") -> str:
    """Cuenta transacciones agrupadas por un campo, con filtros opcionales. Es la mejor para buscar patrones.

    Args:
        agrupar_por: comercio, terminal, dia, marca, producto, modo_ingreso, rubro, codigo_respuesta, aprobada o cuotas.
        comercio: filtro opcional por nombre exacto del comercio.
        terminal: filtro opcional por terminal.
        modo_ingreso: filtro opcional por modo de ingreso.
        codigo_respuesta: filtro opcional por código de respuesta.
        aprobada: "si" o "no", filtro opcional.
    """
    if agrupar_por not in datos.CAMPOS:
        return _json({"error": f"campo inválido, usá uno de {list(datos.CAMPOS)}"})
    filas = datos.filtrar(comercio=comercio, terminal=terminal, modo_ingreso=modo_ingreso,
                          codigo_respuesta=codigo_respuesta, aprobada=aprobada)
    return _json({"total": len(filas), "conteo": datos.contar_por(agrupar_por, filas)})


@tool
def describir_codigo(codigo_respuesta: str) -> str:
    """Devuelve qué significa un código de respuesta ISO 8583 (por ejemplo "51" o "58").

    Args:
        codigo_respuesta: código de dos dígitos.
    """
    return _json({"codigo": codigo_respuesta, "significado": datos.CODIGOS.get(codigo_respuesta, "desconocido")})


@tool
def resumen_comercio(comercio: str) -> str:
    """Resumen de un comercio: tasa de aprobación, rechazos por código y por terminal, y liquidación del mes
    (monto aprobado, arancel cobrado y neto a pagarle al comercio).

    Args:
        comercio: nombre exacto del comercio.
    """
    filas = datos.filtrar(comercio=comercio)
    if not filas:
        comercios = sorted({t["comercio"] for t in datos.transacciones()})
        return _json({"error": "comercio no encontrado", "comercios": comercios})
    aprobadas = [t for t in filas if t["aprobada"] == "si"]
    rechazadas = [t for t in filas if t["aprobada"] == "no"]
    bruto = sum(t["monto"] for t in aprobadas)
    arancel = sum(t["monto"] * datos.ARANCEL[t["producto"]] for t in aprobadas)
    return _json({
        "comercio": comercio, "rubro": filas[0]["rubro"], "cantidad": len(filas),
        "tasa_aprobacion": round(len(aprobadas) / len(filas), 3),
        "rechazos_por_codigo": datos.contar_por("codigo_respuesta", rechazadas),
        "rechazos_por_terminal": datos.contar_por("terminal", rechazadas),
        "transacciones_por_terminal": datos.contar_por("terminal", filas),
        "liquidacion": {"bruto": round(bruto, 2), "arancel": round(arancel, 2), "neto": round(bruto - arancel, 2)},
    })


TODAS = [buscar_transacciones, contar_transacciones, describir_codigo, resumen_comercio]

PROMPT_ANALISTA = (
    "Sos un analista de operaciones de un adquirente: procesás los pagos con tarjeta de los comercios. "
    "Respondés con datos de las herramientas, nunca inventes números. "
    "No pidas aclaraciones: si la pregunta es amplia, analizá todos los datos con las herramientas. "
    "Para buscar patrones usá contar_transacciones con filtros y agrupaciones, en vez de traer transacciones sueltas. "
    "Respondés en español rioplatense, en pocas líneas."
)
