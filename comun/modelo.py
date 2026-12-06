"""Cómo se crea el modelo de Bedrock en todos los pasos.

Credenciales, en este orden:
1. AWS_BEARER_TOKEN_BEDROCK: la API key de Bedrock que reparte quien da el taller (la más simple).
2. AWS_PROFILE: un perfil de AWS con acceso a Bedrock (por ejemplo, tu SSO).
"""
from __future__ import annotations

import os

import boto3
from strands.models import BedrockModel
from strands.models.bedrock import CacheConfig

REGION = os.environ.get("AWS_REGION", "us-east-1")
# Perfil de inferencia de Haiku 4.5 (barato y rápido). Para probar otro: MODELO=us.anthropic.claude-sonnet-4-6
MODELO = os.environ.get("MODELO", "us.anthropic.claude-haiku-4-5-20251001-v1:0")

# Precio por millón de tokens (US$) de Haiku 4.5, para estimar el costo de cada corrida.
PRECIOS = {"entrada": 1.0, "salida": 5.0, "cache_lectura": 0.1, "cache_escritura": 1.25}


def modelo(cache: bool = False, temperatura: float = 0.2) -> BedrockModel:
    """Modelo de Bedrock listo para un Agent. cache=True activa la caché de prompt (paso 5)."""
    perfil = None if os.environ.get("AWS_BEARER_TOKEN_BEDROCK") else os.environ.get("AWS_PROFILE")
    sesion = boto3.Session(profile_name=perfil, region_name=REGION)
    extra = {"cache_config": CacheConfig(strategy="auto")} if cache else {}
    return BedrockModel(model_id=MODELO, boto_session=sesion, temperature=temperatura, max_tokens=4000, **extra)


def costo(uso: dict) -> float:
    """US$ estimados de una corrida a partir de result.metrics.accumulated_usage."""
    p = PRECIOS
    usd = (uso.get("inputTokens", 0) * p["entrada"] + uso.get("outputTokens", 0) * p["salida"]
           + uso.get("cacheReadInputTokens", 0) * p["cache_lectura"]
           + uso.get("cacheWriteInputTokens", 0) * p["cache_escritura"])
    return round(usd / 1_000_000, 5)


def uso_total(result) -> dict:
    """Tokens de toda la corrida, incluidos subagentes y agentes usados como herramienta.

    result.metrics.accumulated_usage cuenta solo al agente principal; invocation_context.usage suma todo el pedido.
    """
    ctx = getattr(result, "invocation_context", None)
    return dict(ctx.usage) if ctx is not None else result.metrics.accumulated_usage


def resumen(result) -> str:
    """Una línea con tokens y costo, para mostrar al final de cada ejemplo."""
    uso = uso_total(result)
    return (f"[{result.metrics.cycle_count} vueltas · {uso.get('totalTokens', 0):,} tokens "
            f"(caché leída {uso.get('cacheReadInputTokens', 0):,}) · ≈ US$ {costo(uso):.4f}]")
