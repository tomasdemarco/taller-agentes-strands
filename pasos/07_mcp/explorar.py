"""Paso 7, ejercicio: hablarle al servidor MCP sin agente y sin modelo (no cuesta nada).

Muestra lo mismo que recibe el modelo: el nombre, la descripción y los parámetros de cada herramienta.
Después llama a probar_venta directamente, como lo haría cualquier cliente MCP.

Uso: python pasos/07_mcp/explorar.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from comun import mcp_repo  # noqa: E402

with mcp_repo.cliente() as cliente:  # arranca el servidor; al salir del with, lo cierra
    herramientas = cliente.list_tools_sync()
    print(f"El servidor ofrece {len(herramientas)} herramientas:\n")
    for h in herramientas:
        spec = h.tool_spec
        parametros = ", ".join(spec["inputSchema"]["json"].get("properties", {})) or "sin parámetros"
        print(f"- {spec['name']}({parametros})\n    {spec['description'].splitlines()[0]}")

    print("\nprobar_venta, sin modelo:")
    for cuotas in (11, 12, 13):
        resultado = cliente.call_tool_sync(f"prueba-{cuotas}", "probar_venta", {"cuotas": cuotas})
        respuesta = json.loads(resultado["content"][0]["text"])["respuesta"]
        print(f"  {cuotas} cuotas → {respuesta['codigo_respuesta']} {respuesta['mensaje']}")
