# Paso 8: harness

[strands-harness](https://pypi.org/project/strands-harness/) arma un `Agent` con piezas ya resueltas: gestión de contexto, caché, subagentes, shell, edición de archivos, memoria entre sesiones y skills. Con `create_harness(...)` elegís cuáles prender.

```powershell
python pasos/08_harness/agente.py
```

Acá prendemos solo:
- `builtin_tools=["subagent"]`: el agente puede delegar una sub-investigación a un agente hijo con contexto limpio. El padre recibe solo la conclusión, no todo lo que el hijo leyó.
- `context_manager="auto"`: recorta y archiva contexto cuando crece (agrega la herramienta `retrieve_context` para recuperarlo).

Y apagamos shell, web, archivos, memoria, sesión y skills. Cada herramienta prendida es un permiso más que le das al modelo.

## Resultado de prueba

El pedido: diagnóstico de los 4 comercios con más transacciones.

| | Vueltas | Tokens | Costo |
|---|---|---|---|
| Agent común | 3 | 8.656 | US$ 0,015 |
| Harness, 4 subagentes (uno por comercio) | 4 | 56.890 | US$ 0,076 |

En este problema el harness sale 5 veces más caro: los datos son chicos y cada subagente paga su propio prompt y sus herramientas. Los subagentes convienen cuando cada sub-investigación lee mucho (por ejemplo, recorrer archivos de un repositorio grande) y al padre le alcanza la conclusión. En un caso real así, un plan de desarrollo que lee código bajó de US$ 1,66 a 1,05 con este mismo armado.

Regla: medí antes de prender. El paso 5 te da cómo.

## Ejercicio

Sacá la `PISTA` del prompt y volvé a correr. ¿El harness delega igual?

<details><summary>Solución</summary>

Normalmente no delega, o delega menos: con datos chicos el modelo resuelve solo y el costo queda parecido al del Agent común. La herramienta `subagent` está disponible, pero el prompt decide si se usa. Si querés que delegue en casos concretos, decile cuándo ("para cada componente grande, delegá...").
</details>
