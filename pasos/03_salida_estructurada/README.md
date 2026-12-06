# Paso 3: salida estructurada

Con `structured_output_model=UnaClasePydantic`, el agente termina devolviendo un objeto validado en `resultado.structured_output`. El código que sigue no tiene que parsear texto: por ejemplo, decide si abrir un ticket.

```powershell
python pasos/03_salida_estructurada/agente.py
```

Qué mirar:
- Las descripciones de los `Field` también son instrucciones para el modelo.
- `Literal[...]` restringe los valores posibles. `origen` obliga al agente a decidir si el problema es del emisor, de la terminal o del comercio, que es la primera pregunta que se hace un adquirente.
- El agente sigue usando herramientas antes de armar el objeto.

Ojo: en las pruebas el título dijo "problemas de comunicación" de la terminal, cuando el 58 indica configuración o software. El agente no tenía la herramienta que explica los códigos. Que el formato sea válido no garantiza que el contenido sea cierto.

## Ejercicio

Cambiá el esquema para que devuelva una **lista** de hallazgos, uno por comercio con rechazos, y ordenala por severidad.

<details><summary>Solución</summary>

```python
class Informe(BaseModel):
    hallazgos: list[Hallazgo]

resultado = agente("Armá un hallazgo por cada comercio que tenga rechazos.", structured_output_model=Informe)
orden = {"alta": 0, "media": 1, "baja": 2}
for h in sorted(resultado.structured_output.hallazgos, key=lambda h: orden[h.severidad]):
    print(h.severidad, h.comercio, h.origen, h.titulo)
```
</details>
