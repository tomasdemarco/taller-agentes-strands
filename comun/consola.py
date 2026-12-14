"""Preguntas por consola que no se confunden con teclas apretadas mientras el agente pensaba (paso 8)."""
from __future__ import annotations

import re
import sys

# Códigos que manda la terminal con las flechas, Esc, Inicio, etc. (por ejemplo "\x1b[A").
_ESCAPE = re.compile(r"\x1b\[[0-9;]*[A-Za-z~]?|\x1b.?")


def _descartar_lo_tecleado() -> None:
    """Tira lo que se escribió antes de que apareciera la pregunta (si no, input() lo lee como respuesta)."""
    if not sys.stdin.isatty():
        return
    try:
        import termios
        termios.tcflush(sys.stdin, termios.TCIFLUSH)
    except ImportError:  # Windows
        import msvcrt
        while msvcrt.kbhit():
            msvcrt.getwch()


def limpiar(texto: str) -> str:
    return _ESCAPE.sub("", texto).replace("\ufeff", "").strip()


def elegir(pregunta: str, opciones: str) -> str:
    """Pregunta hasta que la respuesta empiece con una de las letras de `opciones` y devuelve esa letra."""
    _descartar_lo_tecleado()
    while True:
        respuesta = limpiar(input(pregunta)).lower()
        if respuesta[:1] and respuesta[0] in opciones:
            return respuesta[0]
        print(f"  Respondé una de estas letras: {', '.join(opciones)}")


def texto(pregunta: str) -> str:
    _descartar_lo_tecleado()
    return limpiar(input(pregunta))
