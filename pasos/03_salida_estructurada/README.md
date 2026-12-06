# Paso 3: salida estructurada

Con `structured_output_model=UnaClasePydantic`, el agente termina devolviendo un objeto validado en `resultado.structured_output`. El código que sigue no tiene que parsear texto.

```powershell
python pasos/03_salida_estructurada/agente.py
```

Qué mirar:
- Las descripciones de los `Field` también son instrucciones para el modelo.
- `Literal["baja", "media", "alta"]` restringe los valores posibles. Si el modelo devuelve otra cosa, Strands le pide que lo corrija.
- El agente sigue usando herramientas antes de armar el objeto.

Ojo: el agente solo tiene `buscar_transacciones`, no la herramienta que explica los códigos. Puede que el título describa mal el código 91. Validar el formato no garantiza que el contenido sea cierto.

## Ejercicio

Cambiá el esquema para que devuelva una **lista** de hallazgos, uno por marca, y ordenala por severidad.

<details><summary>Solución</summary>

```python
class Informe(BaseModel):
    hallazgos: list[Hallazgo]

resultado = agente("Armá un hallazgo por cada marca (visa, mastercard, amex, cabal).",
                   structured_output_model=Informe)
orden = {"alta": 0, "media": 1, "baja": 2}
for h in sorted(resultado.structured_output.hallazgos, key=lambda h: orden[h.severidad]):
    print(h.severidad, h.marca, h.titulo)
```
</details>
