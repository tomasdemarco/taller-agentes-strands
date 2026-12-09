"""Acceso a lo que tiene a mano quien atiende el reclamo: el reclamo, el log de producción y los despliegues."""
from __future__ import annotations

import collections
import csv
import functools
import json
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CASO = RAIZ / "caso"
API = RAIZ / "api-autorizaciones"
CAMPOS = ("comercio", "comercio_id", "terminal_id", "marca", "producto", "cuotas", "modo_ingreso",
          "codigo_respuesta", "version_api", "dia")


def reclamo() -> str:
    return (CASO / "reclamo-RC-2041.md").read_text(encoding="utf-8")


@functools.lru_cache(maxsize=1)
def autorizaciones() -> tuple[dict, ...]:
    with (CASO / "autorizaciones_noviembre.jsonl").open(encoding="utf-8") as f:
        return tuple({**(a := json.loads(linea)), "dia": a["fecha"][:10]} for linea in f)


def despliegues() -> list[dict]:
    with (CASO / "despliegues.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def filtrar(**filtros) -> list[dict]:
    """Autorizaciones que cumplen todos los filtros (comparación exacta, sin mayúsculas). Filtro vacío = no filtra."""
    activos = {k: str(v).lower() for k, v in filtros.items() if v not in (None, "")}
    return [a for a in autorizaciones() if all(str(a.get(k, "")).lower() == v for k, v in activos.items())]


def contar_por(campo: str, filas: list[dict]) -> dict[str, int]:
    conteo = collections.Counter(str(a[campo]) for a in filas)
    if campo == "dia":  # por fecha, para que el primer día sea el primero de la lista
        return dict(sorted(conteo.items()))
    return dict(conteo.most_common())
