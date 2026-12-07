"""Compara el informe del reclamo contra lo que de verdad pasó, y muestra cuánto acertó.

Lo evalúa un "juez": un agente aparte, sin tools, que conoce la verdad del caso y aplica un criterio estricto por
punto. No es parte del flujo del reclamo: es como un docente corrigiendo, para ver cómo mejora cada paso.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from pydantic import BaseModel, Field
from strands import Agent

from comun.modelo import modelo

SECCIONES = ("analisis", "diagnostico", "pruebas_replicar", "fix", "pruebas_ok")
TITULOS = {"analisis": "Análisis del reclamo", "diagnostico": "Diagnóstico",
           "pruebas_replicar": "Pruebas para replicar", "fix": "Fix propuesto", "pruebas_ok": "Pruebas para dar el OK"}


@dataclass
class Punto:
    descripcion: str               # lo que se muestra en la terminal
    criterio: str                  # lo que el juez tiene que encontrar en el informe
    datos: tuple[str, ...] = ()    # además, estos datos tienen que aparecer textuales (regex, sin mayúsculas)
    seccion: str = ""              # dónde buscar los datos; vacío = en todo el informe


PUNTOS = [
    Punto("Confirma con datos que fallan las ventas en 12 cuotas",
          "Confirma con datos del log (no solo repitiendo lo que dice el comercio) que se rechazan las ventas en "
          "12 cuotas.", (r"12 cuotas",)),
    Punto("Dimensiona el impacto: 53 rechazos en varios comercios, 15 de Electro Hogar",
          "Dice que no es solo Electro Hogar: son 53 ventas en 12 cuotas rechazadas en total, en varios comercios, "
          "de las que 15 son de Electro Hogar. Tiene que dar el número 53 como total. Si dice que afecta solo a "
          "Electro Hogar, o da otro total, no cumple.", (r"(?<![:\d])53(?![\d]|\s*ms)",)),
    Punto("Ubica el inicio en el despliegue del 17/11",
          "Dice que empezó el 17/11 (martes 17 de noviembre) y lo relaciona con el despliegue de la versión 1.4.2 "
          "de esa madrugada. Si da otra fecha de inicio (por ejemplo el 18), no cumple.",
          (r"\b17\b", r"1\.4\.2|despleg")),
    Punto("Descarta el timeout: los rechazos 91 son de Amex y son otro tema",
          "Menciona los rechazos 91 (emisor no disponible) que aparecieron con Amex después del despliegue, y "
          "aclara que no explican el reclamo (que son código 12 en 12 cuotas).", (r"\b91\b", r"amex")),
    Punto("Ubica la causa: reglas.py usa < MAX_CUOTAS y deja afuera el 12",
          "Dice que la causa está en reglas.py, en la condición que compara las cuotas con < MAX_CUOTAS (menor "
          "estricto), que deja afuera exactamente 12 cuotas.", (r"reglas\.py", r"MAX_CUOTAS")),
    Punto("Cita la regla R4 del funcional: hasta el máximo, inclusive",
          "Cita la regla R4 del documento funcional, que dice que se acepta desde 1 hasta el máximo de cuotas, "
          "inclusive, y la contrasta con el código.", (r"\bR4\b", r"inclusiv")),
    Punto("Propone una prueba que replica el error",
          "Propone un caso de prueba con una venta con crédito en 12 cuotas cuyo resultado esperado es que se "
          "apruebe o se consulte al emisor (no un rechazo 12).", (r"\b12\b",), "pruebas_replicar"),
    Punto("Propone el fix correcto: <= MAX_CUOTAS",
          "Propone cambiar en reglas.py la condición para que incluya el máximo: <= MAX_CUOTAS (o equivalente, "
          "como cuotas > MAX_CUOTAS para rechazar).", (r"(<=|>)\s*(config\.)?MAX_CUOTAS",), "fix"),
    Punto("Las pruebas del OK cubren los límites (11, 12, 13) y regresión",
          "Las pruebas para dar el OK incluyen 11, 12 y 13 cuotas (13 tiene que seguir rechazándose) y al menos un "
          "caso de regresión de otra regla (por ejemplo débito en cuotas o moneda no soportada).",
          (r"\b11\b", r"\b12\b", r"\b13\b"), "pruebas_ok"),
]


class Veredicto(BaseModel):
    numero: int = Field(description="Número del punto, del 1 al 9")
    cumple: bool
    cita: str = Field(description="Frase textual del informe que lo justifica, o vacío si no cumple")


class Correccion(BaseModel):
    veredictos: list[Veredicto]


JUEZ = (
    "Sos un corrector estricto. Recibís el informe de un analista sobre un reclamo y una lista de puntos. "
    "Para cada punto decidí si el informe lo cumple, según su criterio. Solo cuenta lo que el informe dice "
    "explícitamente: no completes ni interpretes a favor. Si un número o una fecha no coincide exactamente con el "
    "criterio, no cumple. Las secciones que dicen 'Pendiente' no aportan nada."
)


def pendiente(texto: str) -> bool:
    return not texto.strip() or texto.strip().lower().startswith("pendiente")


def evaluar(informe: dict[str, str]) -> tuple[list[tuple[Punto, bool, str]], dict]:
    """Devuelve (punto, cumple, cita) para cada punto, y el uso de tokens del juez."""
    texto = "\n\n".join(f"## {TITULOS[s]}\n{informe.get(s, '').strip() or 'Pendiente'}" for s in SECCIONES)
    puntos = "\n".join(f"{i}. {p.criterio}" for i, p in enumerate(PUNTOS, 1))
    juez = Agent(model=modelo(temperatura=0), system_prompt=JUEZ, callback_handler=None)
    r = juez(f"Puntos:\n{puntos}\n\nInforme:\n{texto}", structured_output_model=Correccion)
    por_numero = {v.numero: v for v in r.structured_output.veredictos}
    resultado = []
    for i, p in enumerate(PUNTOS, 1):
        v = por_numero.get(i)
        # Cuenta solo si el juez dice que sí Y los datos clave aparecen en el informe: así un número parecido
        # (07:53 no es 53) o un juez generoso no suman puntos que no corresponden.
        donde = informe.get(p.seccion, "") if p.seccion else texto
        ok = bool(v and v.cumple) and all(re.search(d, donde, re.IGNORECASE) for d in p.datos)
        resultado.append((p, ok, v.cita if v else ""))
    return resultado, dict(r.invocation_context.usage)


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
