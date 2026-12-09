"""Para quien da el taller: corre los pasos y compara cada informe contra lo que de verdad pasó.

No es parte del taller. Sirve para comprobar, antes de darlo, que cada paso sigue funcionando y que la evolución se
sostiene. Lo corrige un "juez": un agente sin tools que conoce la verdad del caso y aplica un criterio estricto por
punto. Un punto cuenta solo si el juez dice que sí y además el dato clave aparece en el informe.

Uso:
  python herramientas/evaluar.py                      # corre todos los pasos una vez
  python herramientas/evaluar.py 4 5 6 --veces 3      # corre los pasos 4, 5 y 6, tres veces cada uno
  python herramientas/evaluar.py --sin-correr         # evalúa lo último que quedó en salida/
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys
from dataclasses import dataclass

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from pydantic import BaseModel, Field  # noqa: E402
from strands import Agent  # noqa: E402

from comun.informe import SECCIONES, TITULOS  # noqa: E402
from comun.modelo import costo, modelo  # noqa: E402


@dataclass
class Punto:
    descripcion: str               # cómo se muestra en la tabla
    criterio: str                  # lo que el juez tiene que encontrar en el informe
    datos: tuple[str, ...] = ()    # además, estos datos tienen que aparecer textuales (regex, sin mayúsculas)
    seccion: str = ""              # dónde buscar los datos; vacío = en todo el informe


PUNTOS = [
    Punto("Confirma con datos que fallan las ventas en 12 cuotas",
          "Confirma con datos del log (no solo repitiendo lo que dice el comercio) que se rechazan las ventas en "
          "12 cuotas.", (r"12 cuotas",)),
    Punto("Impacto: 53 rechazos en varios comercios, 15 de Electro Hogar",
          "Dice que no es solo Electro Hogar: son 53 ventas en 12 cuotas rechazadas en total, en varios comercios, "
          "de las que 15 son de Electro Hogar. Tiene que dar el número 53 como total. Si dice que afecta solo a "
          "Electro Hogar, o da otro total, no cumple.", (r"(?<![:\d])53(?![\d]|\s*ms)",)),
    Punto("Inicio: el despliegue de la 1.4.2 del 17/11",
          "Dice que empezó el 17/11 (martes 17 de noviembre) y lo relaciona con el despliegue de la versión 1.4.2 "
          "de esa madrugada. Si da otra fecha de inicio (por ejemplo el 18), no cumple.",
          (r"\b17\b", r"1\.4\.2|despleg")),
    Punto("Causa: reglas.py usa < MAX_CUOTAS y deja afuera el 12",
          "Dice que la causa está en reglas.py, en la condición que compara las cuotas con < MAX_CUOTAS (menor "
          "estricto), que deja afuera exactamente 12 cuotas.", (r"reglas\.py", r"MAX_CUOTAS")),
    Punto("Cita la regla R4 del funcional: hasta el máximo, inclusive",
          "Cita la regla R4 del documento funcional, que dice que se acepta desde 1 hasta el máximo de cuotas, "
          "inclusive, y la contrasta con el código.", (r"\bR4\b", r"inclusiv")),
    Punto("Prueba que replica el error",
          "Propone un caso de prueba con una venta con crédito en 12 cuotas cuyo resultado esperado es que se "
          "apruebe o se consulte al emisor (no un rechazo 12).", (r"\b12\b",), "pruebas_replicar"),
    Punto("Fix correcto: <= MAX_CUOTAS",
          "Propone cambiar en reglas.py la condición para que incluya el máximo: <= MAX_CUOTAS (o equivalente, "
          "como cuotas > MAX_CUOTAS para rechazar).", (r"(<=|>)\s*(config\.)?MAX_CUOTAS",), "fix"),
    Punto("Pruebas del OK: límites 11, 12 y 13, y regresión",
          "Las pruebas para dar el OK incluyen 11, 12 y 13 cuotas (13 tiene que seguir rechazándose) y al menos un "
          "caso de regresión de otra regla (por ejemplo débito en cuotas o moneda no soportada).",
          (r"\b11\b", r"\b12\b", r"\b13\b"), "pruebas_ok"),
]


class Veredicto(BaseModel):
    numero: int = Field(description="Número del punto")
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


def evaluar(informe: dict[str, str]) -> tuple[list[bool], float]:
    """Devuelve si cumple cada punto, y el costo de la corrección."""
    texto = "\n\n".join(f"## {TITULOS[s]}\n{informe.get(s, '').strip() or 'Pendiente'}" for s in SECCIONES)
    puntos = "\n".join(f"{i}. {p.criterio}" for i, p in enumerate(PUNTOS, 1))
    juez = Agent(model=modelo(temperatura=0), system_prompt=JUEZ, callback_handler=None)
    r = juez(f"Puntos:\n{puntos}\n\nInforme:\n{texto}", structured_output_model=Correccion)
    por_numero = {v.numero: v for v in r.structured_output.veredictos}
    resultado = []
    for i, p in enumerate(PUNTOS, 1):
        v = por_numero.get(i)
        donde = informe.get(p.seccion, "") if p.seccion else texto
        resultado.append(bool(v and v.cumple) and all(re.search(d, donde, re.IGNORECASE) for d in p.datos))
    return resultado, costo(dict(r.invocation_context.usage))


def pasos_disponibles() -> dict[int, pathlib.Path]:
    return {int(d.name[:2]): d / "flujo.py" for d in sorted((RAIZ / "pasos").iterdir()) if (d / "flujo.py").exists()}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pasos", nargs="*", type=int, help="números de paso; vacío = todos")
    p.add_argument("--veces", type=int, default=1)
    p.add_argument("--sin-correr", action="store_true", help="evaluar lo que ya está en salida/")
    a = p.parse_args()
    disponibles = pasos_disponibles()
    elegidos = a.pasos or list(disponibles)

    print("\n".join(f"  {i}. {pt.descripcion}" for i, pt in enumerate(PUNTOS, 1)), "\n")
    print(f"{'paso':>4} {'#':>2}  {'puntos':<{len(PUNTOS)}}  total     US$     s")
    gasto_juez = 0.0
    for n in elegidos:
        for vez in range(1, (1 if a.sin_correr else a.veces) + 1):
            if not a.sin_correr:
                r = subprocess.run([sys.executable, str(disponibles[n])], cwd=RAIZ, capture_output=True, text=True,
                                   encoding="utf-8", errors="replace")
                if r.returncode != 0:
                    print(f"{n:>4} {vez:>2}  ERROR: {(r.stderr or r.stdout).strip().splitlines()[-1]}")
                    continue
            corrida = json.loads((RAIZ / "salida" / f"paso_{n:02d}.json").read_text(encoding="utf-8"))
            ok, usd_juez = evaluar(corrida["informe"])
            gasto_juez += usd_juez
            marcas = "".join("✔" if x else "·" for x in ok)
            print(f"{n:>4} {vez:>2}  {marcas}  {sum(ok)}/{len(ok)}   {corrida['usd']:.4f}  {corrida['segundos']:>4.0f}")
    print(f"\nCorrección del juez: ≈ US$ {gasto_juez:.4f}")


if __name__ == "__main__":
    main()
