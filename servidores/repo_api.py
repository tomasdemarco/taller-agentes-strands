"""Servidor MCP del equipo de la API de autorizaciones (paso 7).

Publica, con el protocolo MCP, las herramientas para consultar su repo: código, documento funcional e historial de git.
Suma una que antes no teníamos: probar_venta, que manda una venta al código de la API y devuelve qué responde.

Cualquier cliente MCP lo puede usar sin copiar código: el agente del paso 7, Kiro, Claude Desktop o VS Code.
El cliente lo arranca como un proceso aparte y le habla por stdin/stdout (transporte "stdio").

Para probarlo solo:  python servidores/repo_api.py   (queda esperando mensajes MCP; se corta con Ctrl+C)
"""
from __future__ import annotations

import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "api-autorizaciones"))  # para importar el código de la API (paquete "app")

from mcp.server.mcpserver import MCPServer  # noqa: E402

from comun import tools_repo  # noqa: E402

servidor = MCPServer("repo-api-autorizaciones")


@servidor.tool()
def listar_archivos() -> str:
    """Lista los archivos del repo de la API de autorizaciones (código, tests, docs y changelog)."""
    return tools_repo.listar_archivos()


@servidor.tool()
def leer_archivo(ruta: str) -> str:
    """Lee un archivo del repo de la API, con números de línea.

    Args:
        ruta: ruta relativa al repo, por ejemplo "app/reglas.py", "docs/funcional.md" o "CHANGELOG.md".
    """
    return tools_repo.leer_archivo(ruta=ruta)


@servidor.tool()
def buscar_en_repo(texto: str) -> str:
    """Busca un texto en todos los archivos del repo de la API. Devuelve archivo, línea y contenido de cada aparición.

    Args:
        texto: lo que hay que buscar, por ejemplo "MAX_CUOTAS".
    """
    return tools_repo.buscar_en_repo(texto=texto)


@servidor.tool()
def leer_funcional() -> str:
    """Lee el documento funcional de la API de autorizaciones: qué tiene que hacer el servicio y sus reglas."""
    return tools_repo.leer_funcional()


@servidor.tool()
def ver_historial() -> str:
    """Historial de commits del repo de la API: hash, fecha, autor y mensaje, del más nuevo al más viejo."""
    return tools_repo.ver_historial()


@servidor.tool()
def ver_commit(hash_commit: str) -> str:
    """Muestra el diff de un commit del repo de la API: qué líneas cambiaron en cada archivo.

    Args:
        hash_commit: el hash corto que muestra ver_historial, por ejemplo "e26c31e".
    """
    return tools_repo.ver_commit(hash_commit=hash_commit)


@servidor.tool()
def probar_venta(cuotas: int, producto: str = "credito", moneda: str = "ARS", monto: float = 1000.0) -> str:
    """Manda una venta al código actual de la API (en memoria, sin red ni datos reales) y devuelve qué responde.
    La tarjeta de prueba es una Visa que el emisor simulado siempre aprueba: si la respuesta no es 00, la rechazó
    una regla del adquirente. Sirve para replicar un error y para comprobar un arreglo.

    Args:
        cuotas: cantidad de cuotas, por ejemplo 12.
        producto: credito o debito.
        moneda: ARS, USD u otra (para probar la regla de moneda).
        monto: importe de la venta.
    """
    from app import config
    from app.main import app
    from fastapi.testclient import TestClient

    pedido = {"comercio_id": "C999", "terminal_id": "C999-T1", "marca": "visa", "producto": producto,
              "bin": "451234", "monto": monto, "moneda": moneda, "cuotas": cuotas, "modo_ingreso": "chip"}
    respuesta = TestClient(app).post("/autorizaciones", json=pedido)
    return json.dumps({"version_api": config.VERSION, "pedido": pedido, "estado_http": respuesta.status_code,
                       "respuesta": respuesta.json()}, ensure_ascii=False)


if __name__ == "__main__":
    import logging
    logging.disable(logging.INFO)  # sin logs de cada pedido: la terminal del agente queda limpia
    servidor.run()  # transporte stdio: el cliente lo arranca y le habla por stdin/stdout
