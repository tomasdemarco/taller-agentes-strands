# Paso 6: caché de prompt y topes

El mismo grafo del paso 5, con dos cosas que hacen falta antes de dejarlo correr solo:

- **Caché de prompt:** `modelo(cache=True)`. Bedrock guarda el principio de la conversación (prompt de sistema y herramientas) y en las vueltas siguientes lo cobra al 10%.
- **Topes:** `set_execution_timeout(240)` para toda la corrida, `set_node_timeout(150)` por agente y `set_max_node_executions(4)`.

```powershell
python pasos/06_cache_y_limites/flujo.py
```

Qué mirar:
- Las líneas marcadas `# NUEVO` en `flujo.py`: son pocas.
- La última línea ahora muestra la caché: cuántos tokens se leyeron de la caché (al 10%) y cuántos se escribieron (al 125%). Los mira el segundo ejercicio.
- Si un agente pasa su tope, el grafo corta con una excepción. El paso la atrapa y muestra un mensaje en lugar de un informe vacío.
- En las pruebas: US$ 0,05, 23 s y 6 de 8 puntos.

## Ejercicio 1: hacé saltar un tope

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

## Ejercicio 2: ¿cuándo ahorra la caché?

Corré el paso 6 tres veces seguidas, sin esperar entre una y otra, y anotá la última línea de cada una.

```bash
python pasos/06_cache_y_limites/flujo.py
```

Lo que pasó en las pruebas:

| Corrida | Caché leída | Caché escrita | Costo |
|---|---|---|---|
| Paso 5 (sin caché), como referencia | — | — | US$ 0,073 |
| Paso 6, primera | 15.119 | 12.299 | US$ 0,069 |
| Paso 6, segunda | 23.064 | 4.344 | US$ 0,059 (−19%) |
| Paso 6, tercera | 23.064 | 0 | US$ 0,052 (−29%) |

<details><summary>Por qué</summary>

- **Primera corrida:** casi todo se escribe en la caché, y escribir cuesta un 25% más que la entrada normal. Se lee algo porque los agentes que dan varias vueltas reusan lo que escribieron en la vuelta anterior.
- **Segunda y tercera:** el prompt de sistema, las herramientas y el reclamo son iguales, así que se leen de la caché al 10%. La caché dura unos 5 minutos: si esperás más, vuelve a escribirse.
- **Por qué no baja más:** la salida del modelo (US$ 5 por millón con Haiku) no se cachea, y lo que cada agente lee con sus herramientas cambia en cada corrida.
- Medimos lo mismo con un solo especialista de 2 vueltas: con caché, la primera corrida salió un 8% **más cara** que sin caché; la segunda, un 41% más barata.
</details>

- **Lo que muestra:** la caché conviene cuando el principio se repite: muchas corridas seguidas (una API con muchos usuarios y el mismo prompt) o agentes con muchas vueltas. Para una corrida suelta y corta, puede costar más.
- **Para pensar:** en el paso 10, cada pedido a la API usa el mismo prompt y las mismas herramientas. Con varios usuarios en pocos minutos, ese principio se lee casi siempre de la caché.