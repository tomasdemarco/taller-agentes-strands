"""Tools de solo lectura sobre el log de producción y los despliegues.

Devuelven JSON chico: totales y agregados, no las 1.800 filas.
"""
from __future__ import annotations

import json

from strands import tool

from comun import caso


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)


@tool
def buscar_autorizaciones(comercio: str = "", cuotas: str = "", codigo_respuesta: str = "", marca: str = "",
                          dia: str = "", limite: int = 10) -> str:
    """Busca autorizaciones en el log de producción de noviembre. Devuelve el total y algunos ejemplos.
    Los filtros vacíos no filtran.

    Args:
        comercio: nombre exacto, por ejemplo "Electro Hogar".
        cuotas: cantidad de cuotas, por ejemplo "12".
        codigo_respuesta: código ISO 8583 de dos dígitos, por ejemplo "00" (aprobada) o "12" (transacción inválida).
        marca: visa, mastercard o amex.
        dia: fecha AAAA-MM-DD.
        limite: cuántos ejemplos devolver (máximo 20).
    """
    filas = caso.filtrar(comercio=comercio, cuotas=cuotas, codigo_respuesta=codigo_respuesta, marca=marca, dia=dia)
    return _json({"total": len(filas), "ejemplos": filas[:max(1, min(limite, 20))]})


@tool
def contar_autorizaciones(agrupar_por: str, comercio: str = "", cuotas: str = "", codigo_respuesta: str = "",
                          marca: str = "", version_api: str = "") -> str:
    """Cuenta autorizaciones del log agrupadas por un campo, con filtros opcionales. Es la mejor para buscar patrones
    y para cualquier número que vayas a informar.

    Args:
        agrupar_por: comercio, terminal_id, marca, producto, cuotas, modo_ingreso, codigo_respuesta, version_api o dia.
        comercio: filtro opcional por nombre exacto del comercio.
        cuotas: filtro opcional por cantidad de cuotas.
        codigo_respuesta: filtro opcional por código de respuesta.
        marca: filtro opcional por marca.
        version_api: filtro opcional por versión de la API que procesó la venta, por ejemplo "1.4.0" o "1.4.2".
    """
    if agrupar_por not in caso.CAMPOS:
        return _json({"error": f"campo inválido, usá uno de {list(caso.CAMPOS)}"})
    filas = caso.filtrar(comercio=comercio, cuotas=cuotas, codigo_respuesta=codigo_respuesta, marca=marca,
                         version_api=version_api)
    return _json({"total": len(filas), "conteo": caso.contar_por(agrupar_por, filas)})


@tool
def ver_despliegues() -> str:
    """Lista los despliegues a producción de noviembre: fecha, servicio, versión y notas."""
    return _json(caso.despliegues())
