"""Tools de solo lectura sobre el repo de la API de autorizaciones: código, documento funcional e historial de git.

Todas trabajan dentro de api-autorizaciones/: el agente no puede leer ni tocar nada afuera, y no puede escribir.
"""
from __future__ import annotations

import json
import subprocess

from strands import tool

from comun.caso import API, RAIZ

MAX_CARACTERES = 6000


def _ruta_segura(ruta: str):
    destino = (API / ruta).resolve()
    if not destino.is_relative_to(API.resolve()):
        raise ValueError("solo se puede leer dentro de api-autorizaciones/")
    return destino


def _git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=30)
    return (r.stdout or r.stderr).strip()


@tool
def listar_archivos() -> str:
    """Lista los archivos del repo de la API de autorizaciones (código, tests, docs y changelog)."""
    archivos = sorted(str(p.relative_to(API)).replace("\\", "/") for p in API.rglob("*")
                      if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts)
    return json.dumps(archivos, ensure_ascii=False)


@tool
def leer_archivo(ruta: str) -> str:
    """Lee un archivo del repo de la API, con números de línea.

    Args:
        ruta: ruta relativa al repo, por ejemplo "app/reglas.py", "docs/funcional.md" o "CHANGELOG.md".
    """
    try:
        lineas = _ruta_segura(ruta).read_text(encoding="utf-8").splitlines()
    except (ValueError, OSError) as e:
        return f"error: {e}"
    texto = "\n".join(f"{i:4d}  {linea}" for i, linea in enumerate(lineas, 1))
    return texto[:MAX_CARACTERES] + ("\n[... recortado]" if len(texto) > MAX_CARACTERES else "")


@tool
def buscar_en_repo(texto: str) -> str:
    """Busca un texto en todos los archivos del repo de la API. Devuelve archivo, línea y contenido de cada aparición.

    Args:
        texto: lo que hay que buscar, por ejemplo "MAX_CUOTAS".
    """
    hallazgos = []
    for p in sorted(API.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts or p.suffix not in (".py", ".md", ".txt", ".toml"):
            continue
        for i, linea in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if texto.lower() in linea.lower():
                hallazgos.append(f"{str(p.relative_to(API)).replace(chr(92), '/')}:{i}: {linea.strip()}")
    return "\n".join(hallazgos[:50]) or "sin resultados"


@tool
def leer_funcional() -> str:
    """Lee el documento funcional de la API de autorizaciones: qué tiene que hacer el servicio y sus reglas."""
    return (API / "docs" / "funcional.md").read_text(encoding="utf-8")


@tool
def ver_historial() -> str:
    """Historial de commits del repo de la API: hash, fecha, autor y mensaje, del más nuevo al más viejo."""
    return _git("log", "--date=format:%Y-%m-%d %H:%M", "--format=%h | %ad | %an | %s", "--", "api-autorizaciones")


@tool
def ver_commit(hash_commit: str) -> str:
    """Muestra el diff de un commit del repo de la API: qué líneas cambiaron en cada archivo.

    Args:
        hash_commit: el hash corto que muestra ver_historial, por ejemplo "e26c31e".
    """
    if not hash_commit.isalnum() or len(hash_commit) > 40:
        return "error: hash inválido"
    diff = _git("show", "--format=%h | %ad | %an | %s", "--date=format:%Y-%m-%d %H:%M", hash_commit, "--",
                "api-autorizaciones")
    return diff[:MAX_CARACTERES]
