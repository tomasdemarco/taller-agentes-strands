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
- El orden de herramientas que eligió. Cambia de una corrida a otra.
- En las pruebas fue de lo general a lo particular: rechazos por comercio, por código, el 58 por comercio, por terminal y por modo. En 6 llamados encontró la terminal C003-T2 con contactless.
- Pero no respondió "desde qué día", que estaba en la pregunta, y ofreció buscarlo después. Los agentes a veces cortan antes de cubrir todo el pedido.

## Ejercicio

Hacé que el agente responda siempre todas las partes de la pregunta. Probá dos caminos: mejorar el prompt de sistema, o pedir la respuesta con salida estructurada (paso 3) con un campo `desde`. ¿Cuál es más confiable?

<details><summary>Solución</summary>

El prompt ayuda ("antes de responder, verificá que cubriste cada parte de la pregunta"), pero el modelo puede ignorarlo. La salida estructurada es más confiable: si el esquema tiene un campo obligatorio, el agente tiene que completarlo.

```python
class Diagnostico(BaseModel):
    comercio: str
    terminal: str
    modo_ingreso: str
    desde: str = Field(description="Primer día con el problema, AAAA-MM-DD. Verificalo agrupando por dia.")

resultado = agente(pregunta, structured_output_model=Diagnostico)
```

La respuesta correcta es 2026-11-16. Regla general: si un dato importa, pedilo en el esquema y que lo calcule una herramienta, no el modelo.
</details>
