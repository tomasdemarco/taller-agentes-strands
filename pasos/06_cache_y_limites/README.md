# Paso 6: caché de prompt y topes

El mismo grafo del paso 5, con dos cosas que hacen falta antes de dejarlo correr solo:

- **Caché de prompt:** `modelo(cache=True)`. Bedrock guarda el principio de la conversación (prompt de sistema y herramientas) y en las vueltas siguientes lo cobra al 10%.
- **Topes:** `set_execution_timeout(240)` para toda la corrida, `set_node_timeout(150)` por agente y `set_max_node_executions(4)`.

```powershell
python pasos/06_cache_y_limites/flujo.py
```

Qué mirar:
- Las líneas marcadas `# NUEVO` en `flujo.py`: son pocas.
- La caché conviene cuando el principio de la conversación se repite muchas veces: agentes con muchas vueltas o con prompts largos. En una corrida corta casi no se nota.
- Si un agente pasa su tope, el grafo corta con una excepción. El paso la atrapa y muestra un mensaje en lugar de un informe vacío.
- En las pruebas: US$ 0,05, 23 s y 6 de 8 puntos.

## Ejercicio: hacé saltar un tope

1. Bajá el tope por agente a 5 segundos.

<details><summary>Ver el cambio</summary>

```python
grafo.set_node_timeout(5)   # antes: 150
```
</details>

2. Corré.

Lo que pasó en las pruebas:

```
La corrida se cortó: Node 'datos' execution timed out after 5s
```

Antes del mensaje, Strands escribe en su log el detalle del error. Volvé a dejar 150.

- **Lo que muestra:** un tope es la diferencia entre "esta corrida no puede costar más de X" y descubrirlo en la factura.
- **No resuelto:** el corte tira todo lo que ya habían hecho los otros especialistas. Un sistema real guardaría los resultados parciales.
