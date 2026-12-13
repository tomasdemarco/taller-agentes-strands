"""El informe del reclamo: sus cinco secciones, y desde el paso 5 también como objeto."""
from __future__ import annotations

import re
import unicodedata

from pydantic import BaseModel, Field

SECCIONES = ("analisis", "diagnostico", "pruebas_replicar", "fix", "pruebas_ok")
TITULOS = {"analisis": "Análisis del reclamo", "diagnostico": "Diagnóstico",
           "pruebas_replicar": "Pruebas para replicar", "fix": "Fix propuesto", "pruebas_ok": "Pruebas para dar el OK"}


def pendiente(texto: str) -> bool:
    return not texto.strip() or texto.strip().lower().startswith("pendiente")


def _sin_tildes(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def separar_secciones(texto: str) -> dict[str, str]:
    """Separa un informe en texto libre por sus títulos (## Análisis del reclamo, ## Diagnóstico, ...)."""
    informe = {s: "" for s in SECCIONES}
    actual = None
    for linea in texto.splitlines():
        titulo = re.match(r"^\s*#+\s*(.+?)\s*$", linea)
        if titulo:
            nombre = _sin_tildes(titulo.group(1))
            actual = next((s for s in SECCIONES if _sin_tildes(TITULOS[s]) in nombre), actual)
            continue
        if actual:
            informe[actual] += linea + "\n"
    return informe


class Diagnostico(BaseModel):
    resumen: str = Field(description="Qué está pasando, en una o dos oraciones")
    rechazos_totales: int = Field(description="Ventas rechazadas por este problema, sumando todos los comercios")
    comercios_afectados: list[str] = Field(description="Nombres de todos los comercios afectados")
    rechazos_del_comercio: int = Field(description="De esos rechazos, cuántos son del comercio que reclamó")
    inicio: str = Field(description="Fecha y hora del primer rechazo, AAAA-MM-DD HH:MM")
    cambio_relacionado: str = Field(description="Qué se desplegó justo antes, con versión y fecha")
    causa_archivo: str = Field(description="Archivo del código donde está la causa")
    causa_condicion: str = Field(description="La línea o condición exacta que produce el rechazo")
    causa_commit: str = Field(description="Hash y mensaje del commit que la introdujo")
    regla_funcional: str = Field(description="La regla del documento funcional que no se cumple, con su id y texto")
    descartado: list[str] = Field(description="Otras explicaciones o hallazgos que no explican el reclamo, con el dato")


class Informe(BaseModel):
    analisis: str = Field(description="Análisis del reclamo: qué reporta el comercio y qué había que verificar")
    diagnostico: Diagnostico
    pruebas_replicar: str = Field(description="Casos de prueba que demuestran el error, o 'Pendiente: ...'")
    fix: str = Field(description="El cambio de código que lo arregla, o 'Pendiente: ...'")
    pruebas_ok: str = Field(description="Casos para dar el arreglo por bueno, o 'Pendiente: ...'")


def a_secciones(inf: Informe) -> dict[str, str]:
    """Pasa el objeto a las cinco secciones de texto que muestra la terminal y evalúa el juez."""
    d = inf.diagnostico
    diagnostico = (
        f"{d.resumen}\n\n"
        f"- Impacto: {d.rechazos_totales} rechazos en {len(d.comercios_afectados)} comercios "
        f"({', '.join(d.comercios_afectados)}); {d.rechazos_del_comercio} son del comercio que reclamó.\n"
        f"- Inicio: {d.inicio}, después de: {d.cambio_relacionado}\n"
        f"- Causa: {d.causa_archivo}, `{d.causa_condicion}` (commit {d.causa_commit})\n"
        f"- Regla funcional: {d.regla_funcional}\n"
        + "".join(f"- Descartado: {x}\n" for x in d.descartado)
    )
    return {s: v.replace("\\n", "\n") for s, v in {  # a veces el modelo escapa los saltos de línea dentro del JSON
        "analisis": inf.analisis, "diagnostico": diagnostico, "pruebas_replicar": inf.pruebas_replicar,
        "fix": inf.fix, "pruebas_ok": inf.pruebas_ok}.items()}
