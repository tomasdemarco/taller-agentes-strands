# Paso 7: las herramientas llegan por MCP

Hasta ahora las herramientas eran funciones de Python que importábamos de `comun/`. En una empresa, el repo de la API es de otro equipo: lo razonable es que **ese equipo** publique cómo se consulta, y que cualquier agente lo use sin copiar código.

Para eso está **MCP** (Model Context Protocol): un protocolo abierto para que un programa ofrezca herramientas y un agente las use. El equipo de la API publica un **servidor MCP** (`servidores/repo_api.py`) y nuestro agente es un **cliente**.

```powershell
python pasos/07_mcp/flujo.py
```

```
         nuestro agente (cliente MCP)                 servidor MCP del equipo de la API
 código ──── MCPClient ──── stdin/stdout ────> servidores/repo_api.py ──> repo api-autorizaciones/
```

Qué mirar:
- **El servidor** (`servidores/repo_api.py`): cada herramienta es una función con `@servidor.tool()`, la misma idea que `@tool` de Strands. Trae una herramienta nueva, `probar_venta`, que manda una venta al código de la API y devuelve qué responde.
- **El cliente** (`comun/mcp_repo.py`): `MCPClient` arranca el servidor como proceso aparte y le habla por stdin/stdout (transporte `stdio`). Para servidores remotos se usa HTTP, con la misma API.
- **En el agente** cambia una línea: `tools=[repo_codigo]`. Strands se conecta, pide la lista de herramientas, las ofrece al modelo y cierra el proceso al terminar. Con `tool_filters` cada especialista ve solo las que necesita.
- **En la terminal** las llamadas se ven igual que antes. Para el agente, una herramienta MCP es una herramienta más.
- En las pruebas: 8 de 8 puntos en 2 de 3 corridas (7 de 8 en la otra), US$ 0,05 a 0,065 y 32 s. Es el primer paso que completa las pruebas, porque `probar_venta` le permite **ejecutar** el caso en vez de imaginarlo.

## Ejercicio: usá el mismo servidor desde Kiro

El servidor no sabe quién lo llama. Cualquier cliente MCP lo puede usar: Kiro, Claude Desktop, VS Code o Cursor.

1. En Kiro, creá `.kiro/settings/mcp.json` en la raíz del repo, con la ruta al Python del venv y al servidor:

```json
{
  "mcpServers": {
    "repo-api": {
      "command": "C:/ruta/al/taller/.venv/Scripts/python.exe",
      "args": ["C:/ruta/al/taller/servidores/repo_api.py"]
    }
  }
}
```

En un Codespace o en Linux/Mac: `".venv/bin/python"` y la ruta con `/`. Si no usás venv, `"python"`.

2. Pedile a Kiro: "Con el servidor repo-api, probá una venta en 12 cuotas y decime qué responde la API".

<details><summary>Qué tiene que pasar</summary>

Kiro llama a `probar_venta` con `cuotas=12` y responde que la API devuelve `12` (Transacción inválida). Es el mismo servidor que usó tu agente: lo escribiste una vez y lo usan dos clientes distintos.
</details>

- **Lo que muestra:** MCP separa quién ofrece las herramientas de quién las usa. El equipo de la API mantiene su servidor, y los agentes de soporte, desarrollo o QA se conectan sin copiar código.
- **Cuidado:** un servidor MCP ejecuta código en tu máquina con tus permisos. Usá servidores de fuentes en las que confíes, y revisá qué herramientas exponen antes de conectarlos.
