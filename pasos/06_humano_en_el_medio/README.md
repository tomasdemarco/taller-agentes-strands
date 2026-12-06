# Paso 6: humano en el medio

El agente **propone** una regla de alerta como objeto estructurado. Una persona la aprueba, la corrige o la omite. Si se aprueba, código común (no el agente) la guarda en `salida/reglas.json`.

```powershell
python pasos/06_humano_en_el_medio/agente.py
```

Qué mirar:
- El agente no tiene ninguna herramienta que escriba. Lo único que puede hacer es proponer.
- "Corregir" vuelve al mismo agente con tu indicación. Como conserva la conversación, ajusta la propuesta sin empezar de cero.
- En las pruebas, la primera propuesta fue Visa contactless con código 05. Al corregir con "enfocate en el 91 de Cabal con QR", la cambió y citó 11 de 25.

Este patrón es el que usa un flujo con aprobaciones por paso: cada agente produce un borrador y nada avanza sin un humano.

## Ejercicio

Antes de guardar, validá con código que la regla tenga sentido: que la marca y el código existan en los datos y que el umbral sea mayor que cero. Si no pasa, rechazala sin preguntar.

<details><summary>Solución</summary>

```python
from comun import datos

def errores(regla: ReglaAlerta) -> list[str]:
    marcas = {t["marca"] for t in datos.transacciones()}
    e = []
    if regla.marca != "*" and regla.marca not in marcas:
        e.append(f"marca desconocida: {regla.marca}")
    if regla.codigo_respuesta not in datos.CODIGOS:
        e.append(f"código desconocido: {regla.codigo_respuesta}")
    if regla.umbral_por_hora <= 0:
        e.append("el umbral tiene que ser mayor que cero")
    return e

# dentro del while, antes del input():
if problemas := errores(regla):
    pedido = "La regla tiene estos errores, corregila: " + "; ".join(problemas)
    continue
```
</details>
