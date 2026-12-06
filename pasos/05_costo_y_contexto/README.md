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

## Ejercicio

Poné `limits={"turns": 2}` y corré la pregunta 3. ¿Qué devuelve el agente y qué dice `stop_reason`?

<details><summary>Solución</summary>

El agente corta antes de terminar de usar herramientas. `stop_reason` indica que se alcanzó el límite y la respuesta queda incompleta. En un sistema real conviene detectar ese caso y mostrarlo ("el análisis se cortó por límite"), en vez de presentar la respuesta parcial como final.
</details>
