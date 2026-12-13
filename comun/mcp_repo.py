"""Cliente MCP para el servidor del equipo de la API (servidores/repo_api.py). Se usa desde el paso 7."""
from __future__ import annotations

import pathlib
import sys

from mcp import StdioServerParameters, stdio_client
from strands.tools.mcp import MCPClient

SERVIDOR = pathlib.Path(__file__).resolve().parents[1] / "servidores" / "repo_api.py"


def cliente(herramientas: list[str] | None = None) -> MCPClient:
    """MCPClient que arranca el servidor como proceso aparte (stdio). Se pasa tal cual en tools=[...] de un Agent:
    Strands lo conecta, pide la lista de herramientas y lo cierra al terminar.

    herramientas: si se indica, el agente ve solo esas (las demás del servidor quedan ocultas).
    """
    filtros = {"allowed": herramientas} if herramientas else None
    return MCPClient(lambda: stdio_client(StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])),
                     tool_filters=filtros)
