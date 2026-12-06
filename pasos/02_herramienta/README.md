# Paso 2: una herramienta

Una herramienta es una función de Python con el decorador `@tool`. El modelo lee su nombre, sus tipos y su docstring, y decide cuándo llamarla y con qué argumentos. Strands ejecuta la función y le devuelve el resultado al modelo.

```powershell
python pasos/02_herramienta/agente.py
```

El caso: Estación Ruta 8 dice que le rechazan pagos con código 58. El agente busca en nuestras transacciones y responde con datos.

Qué mirar:
- El ciclo del agente: el modelo pide la herramienta, Strands la corre, el modelo lee el resultado y responde. Cada ida y vuelta es una "vuelta".
- La docstring es el manual: explica los valores válidos de cada filtro y qué significa cada código.
- La herramienta devuelve un total y pocos ejemplos, no las 600 filas.
- En las pruebas, con un solo llamado encontró 16 rechazos y notó que todos eran de la terminal C003-T2 y contactless.

## Ejercicio

Agregá a `buscar_transacciones` un filtro `terminal` y preguntá: "¿cuántas transacciones rechazó la terminal C003-T2 y con qué códigos?".

<details><summary>Solución</summary>

```python
@tool
def buscar_transacciones(comercio: str = "", terminal: str = "", modo_ingreso: str = "", codigo_respuesta: str = "",
                         limite: int = 20) -> str:
    """...
        terminal: id de la terminal, formato <comercio_id>-T<n>, por ejemplo "C003-T2".
    """
    filas = datos.filtrar(comercio=comercio, terminal=terminal, modo_ingreso=modo_ingreso,
                          codigo_respuesta=codigo_respuesta)
    ...
```

La respuesta correcta es 19 rechazos: 16 con código 58 y 3 de otros códigos. Fijate que la herramienta no cuenta por código: el agente tiene que contar los ejemplos que recibe, y si son más que el `limite` se le escapan. Eso lo resuelve una herramienta de conteo (paso 4).
</details>
