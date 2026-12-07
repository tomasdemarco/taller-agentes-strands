"""Cómo se muestra cada corrida en la terminal, y dónde se guarda para el visor."""
from __future__ import annotations

import json
import pathlib
import sys
import time

from strands.hooks import BeforeToolCallEvent, HookProvider, HookRegistry

from comun import puntaje
from comun.modelo import costo

SALIDA = pathlib.Path(__file__).resolve().parent.parent / "salida"
GRIS, VERDE, ROJO, NEGRITA, FIN = "\033[90m", "\033[32m", "\033[31m", "\033[1m", "\033[0m"
if sys.platform == "win32":
    import os
    os.system("")  # activa los colores en la consola de Windows


def mostrar_actividad(nombre: str) -> HookProvider:
    """Hook para un Agent: antes de cada tool, muestra cuál usa y con qué argumentos, con el nombre del agente."""
    class _Actividad(HookProvider):
        def register_hooks(self, registry: HookRegistry, **_) -> None:
            registry.add_callback(BeforeToolCallEvent, self.antes)

        def antes(self, ev: BeforeToolCallEvent) -> None:
            print(f"{GRIS}  [{nombre}] {ev.tool_use['name']}({_corto(ev.tool_use.get('input'))}){FIN}", flush=True)
    return _Actividad()


def _corto(entrada) -> str:
    if isinstance(entrada, str):
        try:
            entrada = json.loads(entrada)
        except ValueError:
            return entrada[:80]
    if isinstance(entrada, dict):
        return ", ".join(f"{k}={v!r}" for k, v in entrada.items() if v not in ("", None))[:100]
    return ""


class Corrida:
    """Mide tiempo y costo de una corrida completa, y al final muestra el informe y el puntaje."""

    def __init__(self, paso: int, titulo: str):
        self.paso, self.titulo, self.usos, self.inicio = paso, titulo, [], time.time()
        print(f"{NEGRITA}Paso {paso}: {titulo}{FIN}\nReclamo RC-2041 · Electro Hogar · ventas en 12 cuotas\n")

    def sumar(self, result) -> None:
        ctx = getattr(result, "invocation_context", None)
        self.usos.append(dict(ctx.usage) if ctx is not None else result.metrics.accumulated_usage)

    def terminar(self, informe: dict[str, str]) -> None:
        segundos = time.time() - self.inicio
        usd = sum(costo(u) for u in self.usos)
        tokens = sum(u.get("totalTokens", 0) for u in self.usos)
        print(f"\n{NEGRITA}━━━ Informe del reclamo ━━━{FIN}")
        for s in puntaje.SECCIONES:
            texto = informe.get(s, "").strip()
            print(f"\n{NEGRITA}{puntaje.TITULOS[s]}{FIN}")
            print(f"{GRIS}pendiente{FIN}" if puntaje.pendiente(texto) else texto)
        resultado, uso_juez = puntaje.evaluar(informe)
        aciertos = sum(ok for _, ok, _ in resultado)
        print(f"\n{NEGRITA}━━━ Puntaje: {aciertos} de {len(resultado)} ━━━{FIN}")
        for p, ok, cita in resultado:
            print(f"  {VERDE + '✔' if ok else ROJO + '✘'}{FIN} {p.descripcion}")
            if ok and cita:
                print(f"{GRIS}      «{cita[:110]}»{FIN}")
        print(f"\n{tokens:,} tokens · ≈ US$ {usd:.4f} · {segundos:.0f} s"
              f"{GRIS}   (corrección del juez aparte: ≈ US$ {costo(uso_juez):.4f}){FIN}")
        SALIDA.mkdir(exist_ok=True)
        (SALIDA / f"paso_{self.paso:02d}.json").write_text(json.dumps({
            "paso": self.paso, "titulo": self.titulo, "informe": informe, "aciertos": aciertos,
            "puntos": [{"descripcion": p.descripcion, "ok": ok, "cita": cita} for p, ok, cita in resultado],
            "tokens": tokens, "usd": round(usd, 5), "segundos": round(segundos, 1),
        }, ensure_ascii=False, indent=2), encoding="utf-8")
