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

## Ejercicio: sumale una herramienta al servidor

El servidor no sabe quién lo llama: le sirve igual a un agente, a un script o a otro programa. Lo vamos a usar sin agente, a sumarle una herramienta y a ver qué hace falta para que el agente la use.

### 1. Hablale al servidor sin agente (no cuesta nada)

```bash
python pasos/07_mcp/explorar.py
```

Lo que pasó en las pruebas:

```
El servidor ofrece 7 herramientas:

- listar_archivos(sin parámetros)
- leer_archivo(ruta)
[...]
- probar_venta(cuotas, producto, moneda, monto)
    Manda una venta al código actual de la API (en memoria, sin red ni datos reales) y devuelve qué responde.

probar_venta, sin modelo:
  11 cuotas → 00 Aprobada
  12 cuotas → 12 Transacción inválida
  13 cuotas → 12 Transacción inválida
```

La lista es exactamente lo que recibe el modelo: nombre, descripción y parámetros. Las llamadas son las mismas que hace el agente, sin el modelo en el medio.

### 2. Sumale `correr_tests` al servidor

La API tiene tests, y pasan. ¿Por qué no detectaron el error? Sumá al servidor una herramienta que los corra.

<details><summary>Ver el cambio</summary>

En `servidores/repo_api.py`, antes de `if __name__ == "__main__":`

```python
@servidor.tool()
def correr_tests() -> str:
    """Corre los tests del repo de la API con pytest y devuelve qué tests hay y si pasan o fallan."""
    import subprocess

    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider"],
                       cwd=RAIZ / "api-autorizaciones", capture_output=True, text=True, timeout=120)
    lineas = r.stdout.strip().splitlines()
    return "\n".join([x for x in lineas if x.startswith(("PASSED", "FAILED"))] + lineas[-1:])
```
</details>

Volvé a correr `explorar.py`: ahora dice `8 herramientas` y aparece `correr_tests`. El cliente no cambió. Pide la lista cada vez que se conecta.

### 3. Que el agente la use

Corré `python pasos/07_mcp/flujo.py`. En las líneas grises, `correr_tests` no aparece: el especialista de código tiene `tool_filters` con una lista de herramientas permitidas, y la nueva no está.

En `flujo.py` hay que tocar tres lugares:

1. sumar `"correr_tests"` a la lista de `repo_codigo`;
2. en la tarea de `codigo`, pedirle que la use;
3. en el prompt del `integrador`, pedirle que lo ponga en el informe. Si no se lo pedís, el integrador descarta el hallazgo: el esquema `Informe` no tiene un lugar para eso.

<details><summary>Ver el cambio</summary>

```python
repo_codigo = mcp_repo.cliente(["ver_historial", "ver_commit", "leer_archivo", "buscar_en_repo", "probar_venta",
                                "correr_tests"])                                           # 1.

# 2. al final de la tarea de `codigo`:
"... Reportá el código de respuesta de cada prueba. Corré también los tests del repo con correr_tests: si pasan, "
"explicá por qué no detectaron el error."

# 3. al final del prompt del `integrador`:
"... con su resultado. En pruebas_ok decí también por qué los tests actuales no detectaron el error y qué test falta."
```
</details>

Lo que pasó en las pruebas (dos corridas):

```
  [código] correr_tests()
...
Por qué los tests actuales no detectaron el error:
- test_venta_en_9_cuotas_se_aprueba() prueba 9 cuotas (< 12), pasa
- test_cuotas_no_permitidas_se_rechazan() prueba 18 cuotas (> 12), pasa
- Falta el test del caso límite exacto: 12 cuotas, que es donde la condición < vs <= hace diferencia
```

### 4. Qué resolvió y qué no

- **Resuelto:** el informe explica por qué el error llegó a producción: ningún test probaba el límite de 12 cuotas. Para sumar una capacidad, se tocó el servidor una vez; cualquier otro agente que se conecte la tiene.
- **Lo que muestra:** una herramienta disponible no es una herramienta usada. Hizo falta habilitarla en el filtro, pedirla en la tarea y pedir el resultado en la salida.
- **No resuelto:** el puntaje bajó de 8 a 6 y 7 de 8. "Pruebas para dar el OK" se llenó con la explicación y perdió las pruebas de 11, 12 y 13 que pide el juez. Además, el test que propuso usa una función `procesar_venta` que no existe en el repo. El paso 8 resuelve eso: el código corre el test antes de aceptarlo.

Si tenés Kiro, Claude Desktop o VS Code con MCP en tu máquina, podés conectar el mismo servidor: el comando es `python servidores/repo_api.py`, con el Python del venv del taller.