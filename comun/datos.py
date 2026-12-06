"""Acceso a los datos ficticios del taller (sin modelo): lo usan las herramientas de los agentes."""
from __future__ import annotations

import collections
import csv
import functools
import json
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CSV = RAIZ / "datos" / "transacciones.csv"
CODIGOS = json.loads((RAIZ / "datos" / "codigos_respuesta.json").read_text(encoding="utf-8"))
CAMPOS = ("marca", "producto", "modo_ingreso", "rubro", "comercio", "terminal", "dia", "codigo_respuesta", "aprobada",
          "cuotas")
# Arancel ficticio que el adquirente le cobra al comercio sobre cada venta aprobada.
ARANCEL = {"credito": 0.018, "debito": 0.008}


@functools.lru_cache(maxsize=1)
def transacciones() -> tuple[dict, ...]:
    with CSV.open(encoding="utf-8") as f:
        return tuple({**r, "monto": float(r["monto"]), "cuotas": int(r["cuotas"]), "dia": r["fecha"][:10]}
                     for r in csv.DictReader(f))


def filtrar(**filtros) -> list[dict]:
    """Transacciones que cumplen todos los filtros (comparación exacta, sin mayúsculas). Filtro vacío = no filtra."""
    activos = {k: str(v).lower() for k, v in filtros.items() if v not in (None, "")}
    return [t for t in transacciones() if all(str(t.get(k, "")).lower() == v for k, v in activos.items())]


def contar_por(campo: str, filas: list[dict]) -> dict[str, int]:
    return dict(collections.Counter(str(t[campo]) for t in filas).most_common())
