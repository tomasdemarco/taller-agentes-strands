"""Cómo se muestra cada corrida en la terminal, y dónde se guarda para el visor."""
from __future__ import annotations

import json
import pathlib
import sys
import time

from strands.hooks import BeforeToolCallEvent, HookProvider, HookRegistry

from comun.informe import SECCIONES, TITULOS, pendiente
from comun.modelo import costo

SALIDA = pathlib.Path(__file__).resolve().parent.parent / "salida"
GRIS, NEGRITA, FIN = "\033[90m", "\033[1m", "\033[0m"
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
    """Mide tiempo y costo de una corrida completa, y al final muestra el informe del reclamo."""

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
        leida = sum(u.get("cacheReadInputTokens", 0) for u in self.usos)
        escrita = sum(u.get("cacheWriteInputTokens", 0) for u in self.usos)
        print(f"\n{NEGRITA}━━━ Informe del reclamo ━━━{FIN}")
        for s in SECCIONES:
            texto = informe.get(s, "").strip()
            print(f"\n{NEGRITA}{TITULOS[s]}{FIN}")
            print(f"{GRIS}pendiente{FIN}" if pendiente(texto) else texto)
        cache = f" (caché: leída {leida:,}, escrita {escrita:,})" if leida or escrita else ""
        print(f"\n{tokens:,} tokens{cache} · ≈ US$ {usd:.4f} · {segundos:.0f} s")
        SALIDA.mkdir(exist_ok=True)
        (SALIDA / f"paso_{self.paso:02d}.json").write_text(json.dumps({
            "paso": self.paso, "titulo": self.titulo, "informe": informe,
            "tokens": tokens, "cache_leida": leida, "cache_escrita": escrita, "usd": round(usd, 5),
            "segundos": round(segundos, 1),
        }, ensure_ascii=False, indent=2), encoding="utf-8")
