# Paso 5: costo y contexto

El modelo no tiene memoria. En cada vuelta, Strands le reenvía el prompt de sistema, las herramientas y **toda** la conversación. El costo crece con el largo del contexto, no con la cantidad de preguntas.

```powershell
python pasos/05_costo_y_contexto/agente.py
```

Corre la misma conversación de 4 preguntas con tres configuraciones. Un resultado de prueba:

| Configuración | Pregunta 1 | Pregunta 3 | Total |
|---|---|---|---|
| Sin caché | 7.176 tokens de entrada | 11.222 de entrada | US$ 0,045 |
| Con caché | 7.216 de entrada | 10 de entrada + 10.407 leídos de caché | US$ 0,031 |

Las palancas, de la más barata a la más compleja:
1. **Herramientas que devuelven poco.** Un JSON con totales en vez de 600 filas.
2. **Caché de prompt** (`modelo(cache=True)`). Lo leído de caché cuesta un 10% del precio normal. En Haiku 4.5 solo se activa cuando el tramo repetido supera unos 4.000 tokens, por eso la pregunta 1 no la aprovecha.
3. **Límites**: `agente(pregunta, limits={"turns": 12, "total_tokens": 150_000})`. Si se pasa, corta y lo informa en `stop_reason` en lugar de seguir gastando.
4. **Gestor de conversación**: `SummarizingConversationManager` resume los mensajes viejos cuando el contexto se llena. En una conversación corta casi no cambia nada.

Otra cosa que pasó al armar este paso: con un prompt de sistema sin la frase "no pidas aclaraciones", el agente respondía "¿qué comercios querés analizar?" y no usaba herramientas. El prompt de sistema define cuánto se anima a hacer solo.

## Ejercicio: que un corte por límite no pase como respuesta vacía

Un límite protege el bolsillo, pero solo sirve si quien usa el agente se entera de que se activó.

### 1. Probá un límite chico (antes)

En `agente.py`, poné `LIMITES = {"turns": 2}` y dejá una sola configuración: comentá con `#` las llamadas a `conversacion("2. Con caché", ...)` y `conversacion("3. Caché + resumen de lo viejo", ...)`. Corré:

```powershell
python pasos/05_costo_y_contexto/agente.py
```

Lo que pasó en las pruebas:

```
  pregunta 1: entrada  3,171 · caché leída      0 · salida   575 · US$ 0.0060 · ''
  pregunta 2: entrada  8,753 · caché leída      0 · salida   450 · US$ 0.0110 · 'El código **58** es problema nuestro (configuración o softwa'
```

La pregunta 1 gastó US$ 0,006 y devolvió un texto vacío (`''`). La pregunta 1 necesita 3 vueltas (consulta, interpreta, responde) y el límite era 2. El script no avisa nada, así que parece que el agente no supo qué responder. Se repitió igual en las tres corridas.

### 2. Mirá `stop_reason` y avisá

Solo hay que tocar `conversacion()`, en dos lugares:

1. después de `uso = uso_total(r)`, calcular el texto y reemplazarlo si el agente no terminó solo;
2. en el `print`, mostrar ese texto en lugar de `str(r).strip()[:60]`.

<details><summary>Ver el cambio</summary>

```python
        r = agente(pregunta, limits=LIMITES)
        uso = uso_total(r)
        texto = str(r).strip()                                                     # 1. texto de la respuesta
        if r.stop_reason != "end_turn":                                            # 1. "end_turn" = terminó solo;
            texto = f"CORTADA por límite ({r.stop_reason}): sin respuesta"         #    otro valor = lo cortó el límite
        total += costo(uso)
        print(f"  pregunta {i}: entrada {uso.get('inputTokens', 0):>6,} · caché leída "
              f"{uso.get('cacheReadInputTokens', 0):>6,} · salida {uso.get('outputTokens', 0):>5,} "
              f"· US$ {costo(uso):.4f} · {texto[:60]!r}")                           # 2. mostrar el texto nuevo
```
</details>

### 3. Volvé a correr

```powershell
python pasos/05_costo_y_contexto/agente.py
```

Lo que pasó en las pruebas:

```
  pregunta 1: entrada  3,171 · caché leída      0 · salida   575 · US$ 0.0060 · 'CORTADA por límite (limit_turns): sin respuesta'
  pregunta 2: entrada  8,753 · caché leída      0 · salida   454 · US$ 0.0110 · 'El código **58** es problema nuestro (configuración o softwa'
```

### 4. Qué resolvió y qué no

| | Antes | Después |
|---|---|---|
| Pregunta 1 con límite de 2 vueltas | `''` | `CORTADA por límite (limit_turns)` |
| Gasto de la pregunta 1 | US$ 0,0060 | US$ 0,0060 |
| Pregunta 1 respondida | no | no |

- **Resuelto:** el corte ya no se confunde con una respuesta vacía. `stop_reason` vale `end_turn` cuando el agente termina solo y `limit_turns` o `limit_total_tokens` cuando lo corta el límite.
- **No resuelto:** la pregunta sigue sin respuesta y ya se gastó la plata. Un límite corta, no arregla. Qué hacer después (reintentar con más vueltas, pedir una pregunta más acotada) es decisión tuya. Volvé `LIMITES` a su valor original (`{"turns": 12, "total_tokens": 150_000}`) y descomentá las otras dos configuraciones cuando termines.
