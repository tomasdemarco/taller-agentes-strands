# Paso 1: el primer agente

Un `Agent` de Strands con un modelo de Bedrock y un prompt de sistema. Todavía no tiene herramientas, así que solo sabe lo que sabe el modelo.

```powershell
python pasos/01_primer_agente/agente.py
```

Qué mirar:
- `Agent(model=..., system_prompt=...)`: el prompt de sistema define el rol y el tono.
- Llamar `agente("...")` imprime la respuesta mientras se genera y devuelve un `AgentResult`.
- La última línea muestra vueltas, tokens y costo. Una pregunta así cuesta alrededor de un décimo de centavo de dólar.

## Ejercicio

Hacele una segunda pregunta al mismo agente: "¿y el código 51?". ¿Se acuerda de la conversación anterior?

<details><summary>Solución</summary>

```python
agente("¿Y el código 51?")
print(len(agente.messages))  # 4: pregunta, respuesta, pregunta, respuesta
```

Sí se acuerda: el agente guarda la conversación en `agente.messages` y la reenvía entera en cada llamada. Por eso cada pregunta nueva cuesta un poco más que la anterior (lo vemos en el paso 5).
</details>
