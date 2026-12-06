# Paso 4: varias herramientas

Con varias herramientas el agente arma su propio plan: qué contar, cómo agruparlo y cuándo tiene suficiente para concluir. Las herramientas están en [`comun/herramientas.py`](../../comun/herramientas.py):

| Herramienta | Para qué |
|---|---|
| `buscar_transacciones` | total y ejemplos con filtros |
| `contar_transacciones` | conteos agrupados por un campo (la mejor para buscar patrones) |
| `describir_codigo` | qué significa un código de respuesta |
| `resumen_comercio` | tasa de aprobación y rechazos de un comercio |

```powershell
python pasos/04_varias_herramientas/agente.py
```

Qué mirar:
- El orden de herramientas que eligió. Cambia de una corrida a otra.
- Los números de la respuesta. En las pruebas, el agente cruzó "rechazos 91 por marca" y "rechazos 91 por modo" por separado y **dedujo** que Cabal + QR eran 12, sin filtrar por las dos cosas a la vez. El dato real es 11 de 25. El agente suena seguro aunque haya inferido el número.

## Ejercicio

Hacé que el agente verifique el cruce en vez de deducirlo. Hay dos caminos: mejorar el prompt, o agregar a `contar_transacciones` un segundo campo de agrupación. ¿Cuál es más confiable?

<details><summary>Solución</summary>

El prompt ayuda ("verificá cada combinación con un filtro antes de afirmarla"), pero el modelo puede ignorarlo. Es más confiable que la herramienta dé el dato directamente:

```python
@tool
def contar_cruzado(campo_a: str, campo_b: str, codigo_respuesta: str = "") -> str:
    """Cuenta transacciones agrupadas por dos campos a la vez (por ejemplo marca y modo_ingreso).

    Args:
        campo_a: primer campo de agrupación.
        campo_b: segundo campo de agrupación.
        codigo_respuesta: filtro opcional.
    """
    filas = datos.filtrar(codigo_respuesta=codigo_respuesta)
    conteo = collections.Counter(f"{t[campo_a]} + {t[campo_b]}" for t in filas)
    return json.dumps({"total": len(filas), "conteo": dict(conteo.most_common(10))}, ensure_ascii=False)
```

La regla general: si un número importa, que lo calcule el código, no el modelo.
</details>
