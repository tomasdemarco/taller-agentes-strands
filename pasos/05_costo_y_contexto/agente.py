"""Paso 5: costo y contexto. Cada vuelta del agente reenvía TODA la conversación al modelo.

Tres palancas, de la más barata a la más compleja:
1. Herramientas que devuelven poco (ya lo hacen las de comun/herramientas.py).
2. Caché de prompt: lo repetido entre vueltas se cobra 10 veces menos. En Haiku 4.5 solo se activa cuando lo
   repetido supera ~4.000 tokens, así que se nota en conversaciones largas, no en una pregunta suelta.
3. Límites y gestor de conversación: cortar a tiempo y resumir lo viejo.

Uso: python pasos/05_costo_y_contexto/agente.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402
from strands.agent.conversation_manager import SummarizingConversationManager  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import costo, modelo, uso_total  # noqa: E402

PREGUNTAS = [
    "Para cada comercio decime la tasa de aprobación y el código de rechazo más frecuente.",
    "¿Cuáles de esos rechazos son problema nuestro (terminal) y no del emisor?",
    "Para ese problema: ¿qué terminal, qué modo de ingreso y desde qué día? Verificalo con filtros.",
    "Resumí todo en tres viñetas para el gerente de operaciones.",
]
LIMITES = {"turns": 12, "total_tokens": 150_000}  # si se pasa, corta y lo dice en stop_reason


def conversacion(titulo: str, cache: bool, **opciones) -> None:
    agente = Agent(model=modelo(cache=cache), tools=TODAS, system_prompt=PROMPT_ANALISTA,
                   callback_handler=None, **opciones)  # callback_handler=None: no imprime mientras genera
    total = 0.0
    print(f"\n{titulo}")
    for i, pregunta in enumerate(PREGUNTAS, 1):
        r = agente(pregunta, limits=LIMITES)
        uso = uso_total(r)
        total += costo(uso)
        print(f"  pregunta {i}: entrada {uso.get('inputTokens', 0):>6,} · caché leída "
              f"{uso.get('cacheReadInputTokens', 0):>6,} · salida {uso.get('outputTokens', 0):>5,} "
              f"· US$ {costo(uso):.4f} · {str(r).strip()[:60]!r}")
    print(f"  total US$ {total:.4f} · mensajes en memoria: {len(agente.messages)}")


conversacion("1. Sin caché", cache=False)
conversacion("2. Con caché", cache=True)
conversacion("3. Caché + resumen de lo viejo", cache=True,
             conversation_manager=SummarizingConversationManager(summary_ratio=0.5, preserve_recent_messages=6))
# El resumen (3) gasta una llamada extra para resumir, pero mantiene el contexto chico en conversaciones largas.
