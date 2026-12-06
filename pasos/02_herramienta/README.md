# Paso 2: una herramienta

Una herramienta es una función de Python con el decorador `@tool`. El modelo lee su nombre, sus tipos y su docstring, y decide cuándo llamarla y con qué argumentos. Strands ejecuta la función y le devuelve el resultado al modelo.

```powershell
python pasos/02_herramienta/agente.py
```

Qué mirar:
- El ciclo del agente: el modelo pide la herramienta, Strands la corre, el modelo lee el resultado y responde. Cada ida y vuelta es una "vuelta".
- La docstring es el manual: explica los valores válidos de cada filtro.
- La herramienta devuelve un total y pocos ejemplos, no las 500 filas.

## Ejercicio

Agregá a `buscar_transacciones` un filtro `rubro` (los valores están en `datos/transacciones.csv`) y preguntá cuántos rechazos hubo en farmacias.

<details><summary>Solución</summary>

```python
@tool
def buscar_transacciones(marca: str = "", modo_ingreso: str = "", codigo_respuesta: str = "", rubro: str = "",
                         limite: int = 20) -> str:
    """...
        rubro: combustible, turismo, electrodomesticos, indumentaria, libreria, ecommerce, supermercado,
            gastronomia, farmacia o kiosco.
    """
    filas = datos.filtrar(marca=marca, modo_ingreso=modo_ingreso, codigo_respuesta=codigo_respuesta, rubro=rubro)
    ...
```

Si no agregás el rubro a la docstring, el modelo igual puede usarlo, pero adivina los valores. Probá sacarlo y mirá qué pasa. La respuesta correcta es 9 rechazos en farmacias.
</details>
