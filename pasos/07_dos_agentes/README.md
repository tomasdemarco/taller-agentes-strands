# Paso 7: dos agentes

Un analista con herramientas investiga. Un revisor, con otro prompt y sin herramientas, busca afirmaciones sin respaldo. Dos formas de combinarlos:

- **A. En cadena:** el código llama al analista, después le pasa el informe al revisor. El orden lo decidís vos.
- **B. Como herramienta:** `Agent(...).as_tool()` convierte al revisor en una herramienta más del analista, que decide cuándo consultarlo.

```powershell
python pasos/07_dos_agentes/agente.py
```

Qué mirar:
- En B, el costo incluye al revisor: `comun.modelo.resumen()` suma el uso de toda la corrida (`result.invocation_context.usage`), no solo el del agente principal.
- A es más predecible y más fácil de depurar. B es más flexible, pero el analista puede saltearse al revisor.
- En las pruebas, el analista dijo que Estación Ruta 8 tenía la peor tasa (16,6% de rechazo). Es falso: Café del Puerto rechaza el 22,2%. Estación Ruta 8 es la que más rechazos tiene en cantidad, porque es la que más vende. El revisor no lo detectó porque no tiene herramientas: solo puede revisar coherencia, no comprobar números.

## Ejercicio

Dale al revisor `contar_transacciones` y `resumen_comercio` (solo lectura) y volvé a correr. ¿Detecta el error?

<details><summary>Solución</summary>

```python
from comun.herramientas import contar_transacciones, resumen_comercio

revisor = Agent(name="revisor", model=modelo(), tools=[contar_transacciones, resumen_comercio],
                system_prompt=PROMPT_REVISOR + " Verificá cada número con las herramientas.")
```

Normalmente sí, a cambio de más tokens. Un revisor que puede comprobar vale más que uno que solo lee, pero sigue siendo un modelo: para los números que importan, la validación por código del paso 6 es más segura.
</details>
