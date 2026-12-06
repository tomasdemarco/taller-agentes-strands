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
- Un revisor sin herramientas no puede comprobar números, solo coherencia. Si querés que verifique datos, dale herramientas de solo lectura.

## Ejercicio

Hacé que en la versión A, si el revisor marca problemas, el analista reciba la revisión y corrija su informe. Una sola vuelta de corrección, para no entrar en un bucle.

<details><summary>Solución</summary>

```python
if "está bien" not in str(revision).lower():
    corregido = analista(f"Un revisor marcó esto sobre tu informe. Corregí lo que corresponda:\n{revision}")
    print(resumen(corregido))
```

Como `analista` conserva su conversación, sabe de qué informe le hablan. Comparar texto para decidir es frágil: mejor que el revisor devuelva salida estructurada (paso 3), por ejemplo `aprobado: bool` y `problemas: list[str]`.
</details>
