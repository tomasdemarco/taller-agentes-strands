# Paso 2: una herramienta

Hasta el paso 1 el agente solo sabía lo que sabe el modelo. Acá le damos una **herramienta** (tool): una función nuestra que puede pedir que ejecutemos para consultar las transacciones.

Una herramienta es una función de Python con el decorador `@tool`. El modelo no ve el código: ve el nombre, los parámetros y la docstring, y con eso decide cuándo llamarla y con qué valores. Strands ejecuta la función y le devuelve el resultado al modelo.

```powershell
python pasos/02_herramienta/agente.py
```

El caso: Estación Ruta 8 dice que le rechazan pagos con código 58. El agente llama a `buscar_transacciones(comercio="Estación Ruta 8", codigo_respuesta="58")` y responde con datos: 16 rechazos, todos de la terminal C003-T2 y contactless.

Qué mirar:
- Las últimas líneas muestran qué herramienta llamó y con qué argumentos. Esos argumentos los eligió el modelo leyendo la pregunta y la docstring.
- La docstring es el manual: dice qué valores acepta cada parámetro y qué significa cada código.
- La herramienta devuelve un total y pocos ejemplos, no las 600 filas.

## Ejercicio: agregar un filtro

### 1. Probá una pregunta que la herramienta no puede responder

El script acepta una pregunta como argumento:

```powershell
python pasos/02_herramienta/agente.py "¿Cuántas transacciones rechazó la terminal C003-T2 y con qué códigos?"
```

Lo que pasó en las pruebas:

> No tengo una herramienta que me permita filtrar por terminal específica (C003-T2). [...] ¿Podés decirme el nombre del comercio donde está esa terminal?

El agente no puede filtrar por terminal ni pedir solo las rechazadas, porque `buscar_transacciones` no tiene esos parámetros. Lo bueno es que lo dice en vez de inventar.

### 2. Agregá los parámetros que faltan

En `agente.py`, agregale a `buscar_transacciones` dos parámetros, `terminal` y `aprobada`. Hay que tocar tres lugares:

1. la firma de la función;
2. la docstring, para que el modelo sepa qué valores van;
3. la llamada a `datos.filtrar`, para que el filtro se aplique de verdad.

<details><summary>Ver la función completa</summary>

```python
@tool
def buscar_transacciones(comercio: str = "", terminal: str = "", aprobada: str = "", modo_ingreso: str = "",
                         codigo_respuesta: str = "", limite: int = 20) -> str:                # 1. firma
    """Busca transacciones de los comercios que procesamos. Los filtros vacíos no filtran.

    Args:
        comercio: nombre exacto, por ejemplo "Supermercado La Esquina", "Estación Ruta 8", "Café del Puerto".
        terminal: id de la terminal, formato <comercio_id>-T<n>, por ejemplo "C003-T2".          # 2. docstring
        aprobada: "si" para las aprobadas, "no" para las rechazadas.                              # 2. docstring
        modo_ingreso: chip, contactless, qr, ecommerce o manual.
        codigo_respuesta: "00" aprobada, "05" no honrar, "14" tarjeta inválida, "51" fondos insuficientes,
            "54" vencida, "58" no permitida a la terminal, "91" emisor no disponible.
        limite: cuántas transacciones devolver como ejemplo (máximo 50).
    """
    filas = datos.filtrar(comercio=comercio, terminal=terminal, aprobada=aprobada,             # 3. filtro
                          modo_ingreso=modo_ingreso, codigo_respuesta=codigo_respuesta)
    return json.dumps({"total": len(filas), "ejemplos": filas[:max(1, min(limite, 50))]}, ensure_ascii=False)
```
</details>

### 3. Volvé a preguntar

```powershell
python pasos/02_herramienta/agente.py "¿Cuántas transacciones rechazó la terminal C003-T2 y con qué códigos?"
```

Lo que pasó en las pruebas: el agente llamó `buscar_transacciones(terminal="C003-T2", aprobada="no", limite=50)` y respondió:

> La terminal C003-T2 rechazó **19 transacciones** en total. [...] Código 58: 15 rechazos, código 91: 2, código 05: 1.

### 4. Qué resolvió y qué no

| Dato | Respuesta del agente | Dato real | Quién lo calculó |
|---|---|---|---|
| Total de rechazos | 19 | 19 | el código: es el campo `total` que devuelve la herramienta |
| Rechazos con código 58 | 15 | **16** | el modelo, contando los ejemplos uno por uno |

- **Resuelto:** con los parámetros nuevos, el agente pudo hacer la consulta. Los usó bien porque la docstring explica el formato de la terminal y los valores de `aprobada`. Probá borrar esas dos líneas de la docstring y volver a preguntar.
- **No resuelto:** la herramienta no cuenta por código. El agente recibió la lista de rechazos y los contó él, y se equivocó: sus números suman 18, no 19. Los modelos no son buenos contando.

La lección para el paso 4: **si un número importa, que lo calcule una herramienta**. Ahí aparece `contar_transacciones`, que devuelve los conteos ya agrupados.
