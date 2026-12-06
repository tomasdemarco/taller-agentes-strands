# Paso 4: varias herramientas

Con varias herramientas el agente arma su propio plan: qué contar, cómo agruparlo y cuándo tiene suficiente para concluir. Las herramientas están en [`comun/herramientas.py`](../../comun/herramientas.py):

| Herramienta | Para qué |
|---|---|
| `buscar_transacciones` | total y ejemplos con filtros |
| `contar_transacciones` | conteos agrupados por comercio, terminal, día, código, etc. (la mejor para buscar patrones) |
| `describir_codigo` | qué significa un código de respuesta |
| `resumen_comercio` | tasa de aprobación, rechazos por terminal y liquidación del mes (bruto, arancel y neto) |

```powershell
python pasos/04_varias_herramientas/agente.py
```

El caso: Comercial dice que un comercio se quejó por rechazos, pero no sabe cuál. Hay que encontrar si hay rechazos que sean problema nuestro y no del emisor.

Qué mirar:
- El orden de herramientas que eligió. Cambia de una corrida a otra: en las pruebas hizo entre 5 y 12 llamadas.
- Suele ir de lo general a lo particular: rechazos por código, el 58 por comercio, por terminal y por modo de ingreso.
- Casi siempre llega a la misma conclusión: Estación Ruta 8, terminal C003-T2, contactless, desde el 16 de noviembre.

## Ejercicio: una respuesta que el código pueda leer

### 1. Corré el agente varias veces (antes)

```powershell
python pasos/04_varias_herramientas/agente.py
```

La conclusión es la misma, pero cada corrida la escribe distinto y destaca otro número. En 8 corridas:

> **Período:** Desde el 16 de noviembre hasta el 29 de noviembre (16 rechazos totales)

> **Terminal:** C003-T2 (19 de los 25 rechazos) [...] **Tipo de transacción:** Contactless (20 rechazos)

Para el comercio y la terminal, las 8 corridas acertaron. Con los números no: en 2 corridas llamó "rechazos totales" a los 16 con código 58 (la terminal tuvo 19), en 2 dijo "19 de los 25" y en 2 mencionó "20 rechazos" contactless, que son los de todo el comercio, no los de la terminal. Si otro programa tiene que leer la respuesta para abrir un ticket, no sabe cuál es el número ni dónde está.

### 2. Pedí la respuesta con un esquema

En `agente.py` definí una clase con un campo por cada dato que pidió Comercial, cada uno con su descripción. Hay que tocar tres lugares:

1. el import de `BaseModel` y `Field`;
2. la clase `Diagnostico`, con la definición exacta de cada número y de la fecha;
3. la llamada al agente, con `structured_output_model` y la impresión del objeto.

<details><summary>Ver el código completo</summary>

```python
from pydantic import BaseModel, Field  # noqa: E402                                          # 1. import
from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402


class Diagnostico(BaseModel):                                                                 # 2. el esquema
    comercio: str
    terminal: str
    modo_ingreso: str = Field(description="Modo de ingreso de los rechazos con código 58")
    rechazos_58: int = Field(description="Rechazos con código 58 de esa terminal")
    desde: str = Field(description="Primer día con rechazos 58 en esa terminal, AAAA-MM-DD")


agente = Agent(model=modelo(), tools=TODAS, system_prompt=PROMPT_ANALISTA)

resultado = agente(
    "Comercial dice que un comercio se quejó por rechazos en noviembre, pero no saben cuál. Buscá si hay rechazos "
    "que sean problema nuestro (terminal o configuración) y no del emisor: qué comercio, qué terminal, qué tipo de "
    "transacción y desde qué día.",
    structured_output_model=Diagnostico,                                                      # 3. pedir el objeto
)
print(resultado.structured_output.model_dump_json())                                          # 3. imprimirlo
print(resumen(resultado))
```
</details>

### 3. Volvé a correr

```powershell
python pasos/04_varias_herramientas/agente.py
```

Lo que pasó en las pruebas: las 5 corridas devolvieron exactamente esto, con 4 a 7 llamadas a herramientas:

```json
{"comercio":"Estación Ruta 8","terminal":"C003-T2","modo_ingreso":"contactless","rechazos_58":16,"desde":"2026-11-16"}
```

### 4. Qué resolvió y qué no

| Dato | Antes | Después | Real |
|---|---|---|---|
| Rechazos con código 58 | 16 "totales", "19 de 25", "20" | 16 en 5 de 5 | **16** |
| Modo de ingreso | texto libre | `contactless` en 5 de 5 | contactless |
| Desde qué día | "16 de noviembre" (en prosa) | `2026-11-16` en 5 de 5 | 2026-11-16 |
| Leerlo desde código | hay que interpretar el texto | `resultado.structured_output.desde` | |

- **Resuelto:** cada número tiene un nombre y una definición, así que el agente deja de elegir cuál mostrar. El resultado es un objeto que otro programa puede usar.
- **No resuelto:** un campo obligatorio se llena aunque el agente no haya consultado el dato. Probá agregar `rechazos_terminal: int = Field(description="Todos los rechazos de esa terminal, de cualquier código")`. En las pruebas dio 16 en 8 de 11 corridas, y el real es **19**. Ni agregar "cada número tiene que salir de una herramienta" al prompt ni nombrar la herramienta en la descripción lo arregló. Un esquema ordena la respuesta, pero no verifica los datos.
- **Antes de seguir:** en las 8 corridas sin esquema, el agente siempre respondió "desde qué día". La pregunta se responde sola, lo que cambia es que ahora la respuesta es un dato.

Hasta acá el agente corre completo cada vez, aunque cueste. En el paso 5 miramos cuánto cuesta cada corrida y cómo crece el contexto.
