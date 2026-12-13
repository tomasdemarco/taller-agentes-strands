# Paso 5: tres especialistas en paralelo y un integrador

En lugar de un agente que hace todo, armamos un grafo con `GraphBuilder`:

```
datos ─────┐
código ────┼──> integrador (devuelve el Informe como objeto)
funcional ─┘
```

```powershell
python pasos/05_especialistas_en_paralelo/flujo.py
```

Qué mirar:
- Cada especialista tiene un prompt corto, con una tarea concreta, y solo las herramientas que necesita. El de datos tiene la instrucción que faltaba en el paso 3: "el día del primer rechazo, agrupando por dia sin filtrar por comercio".
- Los tres arrancan a la vez (`set_entry_point` en los tres) y el integrador espera a que terminen (`add_edge`). En las líneas grises vas a ver las llamadas mezcladas: es el paralelismo.
- El integrador no tiene herramientas: cruza lo que le pasaron. Usa `structured_output_model=Informe`, así que devuelve un objeto de pydantic validado (`comun/informe.py`), no texto. Si el modelo no cumple el esquema, Strands le pide que lo corrija.
- En las pruebas: US$ 0,05, 28 s y 6 de 8 puntos. Cuesta menos que el paso 4 porque cada agente carga solo su parte.

## Ejercicio: ¿qué aporta cada especialista?

1. En `flujo.py`, sacá a `funcional` del grafo.

<details><summary>Ver el cambio</summary>

```python
for nodo in (datos, codigo):   # antes: (datos, codigo, funcional)
```
</details>

2. Corré dos veces y compará.

Lo que pasó en las pruebas: 4 de 8 en las dos corridas (antes 6 de 8), con US$ 0,045 y 19 s. Se pierden la cita de R4 y la prueba que replica el error con el resultado esperado según el funcional.

- **Lo que muestra:** cada especialista aporta puntos concretos y medibles. Sacarlo ahorra poco y se nota en la calidad.
- **Para pensar:** el puntaje lo pone otro agente (`herramientas/evaluar.py`). Medir con un juez es barato (menos de un centavo por informe) y es la forma de saber si un cambio mejora o empeora.
