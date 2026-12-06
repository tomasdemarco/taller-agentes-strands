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

## Ejercicio: que el revisor pueda comprobar

Un revisor que solo lee puede marcar estilo y coherencia, pero no puede saber si un número es cierto.

### 1. Mirá qué dice el revisor (antes)

```powershell
python pasos/07_dos_agentes/agente.py
```

Alcanza con leer la parte A. Lo que pasó en las pruebas, en dos corridas: el analista afirmó que **Estación Ruta 8** tiene la peor tasa de aprobación (83,4%). Es falso: **Café del Puerto** aprueba el 77,8% (10 de 45 rechazados) y Estación Ruta 8 es la que más rechazos tiene en cantidad porque es la que más vende. El revisor respondió:

> • **Números bien**: 83% está correcto (126/151 = 83,4%). [...]
> • **Falta contexto**: ¿83% es malo comparado con qué? Otros comercios tienen mejor tasa? Sin benchmark, no sabemos si es un problema real.

Pide un benchmark pero no dice que la conclusión es falsa, porque no tiene cómo saberlo. El informe sale con el comercio equivocado.

### 2. Dale una herramienta de comprobación

En `agente.py` hay que tocar tres lugares:

1. importar `json`, `tool` y `datos`;
2. escribir `ranking_comercios`, una herramienta que devuelve la tasa de aprobación de todos los comercios, de peor a mejor;
3. crear al revisor de la parte A con esa herramienta y una frase en el prompt que le diga que la use.

<details><summary>Ver el cambio</summary>

```python
import json                                                                        # 1. imports nuevos
from strands import Agent, tool                                                    # 1. (agregar `tool`)
from comun import datos  # noqa: E402                                             # 1.


@tool                                                                              # 2. herramienta nueva
def ranking_comercios() -> str:
    """Tasa de aprobación de todos los comercios, ordenada de la peor a la mejor."""
    filas = []
    for comercio, total in datos.contar_por("comercio", list(datos.transacciones())).items():
        rechazos = len(datos.filtrar(comercio=comercio, aprobada="no"))
        filas.append({"comercio": comercio, "transacciones": total, "rechazos": rechazos,
                      "tasa_aprobacion": round(1 - rechazos / total, 3)})
    return json.dumps(sorted(filas, key=lambda f: f["tasa_aprobacion"]), ensure_ascii=False)


revisor = Agent(name="revisor", model=modelo(), tools=[ranking_comercios],         # 3. el revisor ahora tiene herramienta
                system_prompt=PROMPT_REVISOR + " Comprobá con la herramienta los números y las comparaciones del informe.")
```
</details>

### 3. Volvé a correr

```powershell
python pasos/07_dos_agentes/agente.py
```

Lo que pasó en las pruebas, en cuatro corridas: el analista volvió a decir que Estación Ruta 8 tiene la peor tasa, y el revisor llamó a `ranking_comercios` y lo corrigió las cuatro veces:

> • **Estación Ruta 8 NO tiene la peor tasa** — es 83,4%, pero **Café del Puerto está peor con 77,8%**. El informe identifica el comercio equivocado.

### 4. Qué resolvió y qué no

| | Antes | Después |
|---|---|---|
| Analista dice que Ruta 8 es la peor | sí | sí |
| Revisor lo marca como falso | no (0 de 2) | sí, con el dato correcto (4 de 4) |
| Tokens del revisor | ~500 | ~2.500 |

- **Resuelto:** el revisor ya puede refutar con datos, no solo opinar. Lo que lo hizo posible fue una herramienta chica y específica para la comprobación que hacía falta.
- **No resuelto:** en la parte A el informe del analista no se corrige: el revisor solo lo marca. Para que el analista corrija, hay que devolverle la revisión, como hace la parte B. Y el revisor sigue siendo un modelo: con `contar_transacciones` y `resumen_comercio` en lugar de `ranking_comercios`, en pruebas detectó el error solo 1 de 4 veces.
