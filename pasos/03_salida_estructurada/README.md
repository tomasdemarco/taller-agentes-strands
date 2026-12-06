# Paso 3: salida estructurada

Con `structured_output_model=UnaClasePydantic`, el agente termina devolviendo un objeto validado en `resultado.structured_output`. El código que sigue no tiene que parsear texto: por ejemplo, decide si abrir un ticket.

```powershell
python pasos/03_salida_estructurada/agente.py
```

Qué mirar:
- Las descripciones de los `Field` también son instrucciones para el modelo.
- `Literal[...]` restringe los valores posibles. `origen` obliga al agente a decidir si el problema es del emisor, de la terminal o del comercio, que es la primera pregunta que se hace un adquirente.
- El agente sigue usando herramientas antes de armar el objeto.
- Las últimas líneas: si `origen` es `terminal` y `severidad` es `alta`, el código imprime que abriría un ticket.

## Ejercicio: que el formato válido también sea cierto

### 1. Corré el script varias veces (antes)

```powershell
python pasos/03_salida_estructurada/agente.py
```

El formato siempre es válido, pero el contenido cambia de una corrida a otra. Lo que pasó en 3 corridas:

| Corrida | `titulo` | `origen` | `severidad` | ¿Abre ticket? |
|---|---|---|---|---|
| 1 | "[...] problemas de contacto"; acción: "falla en lector de chip/contacto" | terminal | alta | sí |
| 2 | "[...] transacción no permitida"; acción: "validar comunicación con el switch" | terminal | alta | sí |
| 3 | "[...] por **falta de fondos**" | **emisor** | media | **no** |

El código 58 no significa falta de fondos (eso es el 51) ni falla de lector: indica configuración o software de la terminal. En la corrida 3 el agente lo atribuyó al emisor y no se abrió ningún ticket. Pasó porque el agente no tiene `describir_codigo`, la herramienta que explica qué significa cada código, y adivinó.

Además `total_rechazos` valió 19 en una corrida y 25 en dos: 19 son los rechazos de la terminal C003-T2 y 25 los de todo Estación Ruta 8.

### 2. Dale la herramienta que falta y precisá el campo

En `agente.py` hay que tocar tres lugares:

1. el import de `describir_codigo`;
2. la lista `tools` del agente;
3. la descripción de `total_rechazos`, para que diga de qué terminal se cuenta.

<details><summary>Ver los cambios</summary>

```python
from comun.herramientas import (PROMPT_ANALISTA, buscar_transacciones, contar_transacciones,  # noqa: E402
                                describir_codigo)                                               # 1. import

class Hallazgo(BaseModel):
    ...
    total_rechazos: int = Field(description="Rechazos de la terminal indicada en el campo terminal")  # 3. precisión
    ...

agente = Agent(model=modelo(), tools=[buscar_transacciones, contar_transacciones, describir_codigo],  # 2. tools
               system_prompt=PROMPT_ANALISTA)
```
</details>

### 3. Volvé a correr

```powershell
python pasos/03_salida_estructurada/agente.py
```

Lo que pasó en las pruebas: con `describir_codigo` (4 corridas) los títulos pasaron a hablar de configuración, por ejemplo:

> Terminal C003-T2 con falla de configuración en Estación Ruta 8

Las 4 corridas dieron `origen: terminal`, `severidad: alta`, acción "revisar configuración y software de la terminal C003-T2" y abrieron ticket. Con la descripción de `total_rechazos` corregida, otras 4 corridas dieron `total_rechazos: 19` las 4 veces.

### 4. Qué resolvió y qué no

| Dato | Antes | Después | Real |
|---|---|---|---|
| `origen` | terminal, terminal, **emisor** | terminal en 4 de 4 | terminal |
| Causa en título y acción | "lector", "comunicación", "falta de fondos" | "configuración" en 4 de 4 | configuración o software (código 58) |
| Ticket | 2 de 3 corridas | 4 de 4 | corresponde |
| `total_rechazos` | 19, 25, 25 | 19 en 4 de 4 | 19 |

- **Resuelto:** al poder consultar el significado del código, el agente dejó de adivinar la causa. La descripción del campo eliminó la ambigüedad entre terminal y comercio.
- **Para recordar:** el formato válido no garantiza un contenido cierto. Un `Literal` te asegura que `origen` sea uno de los cuatro valores, pero no que sea el correcto. Lo que lo hace correcto son las herramientas y las descripciones de los campos.
- **No resuelto:** las 4 corridas con `describir_codigo` tuvieron el mismo `origen`, pero el texto del título sigue variando de una a otra. Si necesitás comparar o contar, usá los campos con `Literal`, no el título.

En el paso 4 el agente tiene todas las herramientas y arma su propio plan.
