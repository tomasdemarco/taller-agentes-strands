# Paso 6: humano en el medio

El agente **propone** un ticket para el equipo de soporte de terminales. Una persona lo aprueba, lo corrige o lo omite. Si se aprueba, código común (no el agente) lo guarda en `salida/tickets.json`. En un sistema real, ese código abriría el ticket en la mesa de ayuda.

```powershell
python pasos/06_humano_en_el_medio/agente.py
```

Qué mirar:
- El agente no tiene ninguna herramienta que escriba. Lo único que puede hacer es proponer.
- "Corregir" vuelve al mismo agente con tu indicación. Como conserva la conversación, ajusta la propuesta sin empezar de cero.
- En las pruebas el ticket encontró bien la terminal (C003-T2) y los 16 rechazos 58, pero puso `desde: 2026-11-01`, el primer día del mes, sin verificarlo. El dato real es 2026-11-16. Probá corregirlo: "verificá desde qué día aparece el 58 agrupando por día".

Este patrón es el que usa un flujo con aprobaciones por paso: cada agente produce un borrador y nada avanza sin una persona.

## Ejercicio: validar el ticket con código antes de que lo vea una persona

Una persona puede aprobar un ticket con un dato mal sin darse cuenta. Hay datos que el código puede comprobar solo.

### 1. Mirá el `desde` del ticket (antes)

```powershell
python pasos/06_humano_en_el_medio/agente.py
```

Cuando pregunte `[a]probar, [c]orregir, [o]mitir:`, respondé `o` para no guardar nada. Lo que pasó en las pruebas, en tres corridas seguidas:

```json
  "terminal": "C003-T2",
  "desde": "2026-11-01",
  "rechazos": 16,
```

Las tres veces el ticket tiene la terminal correcta y `desde: 2026-11-01`, el primer día del mes. El primer rechazo 58 de C003-T2 es del **2026-11-16**. El agente no lo verificó y el ticket lo presenta como un hecho. Además `rechazos` salió 16 en una corrida y 19 en las otras dos.

### 2. Agregá una validación

En `agente.py` hay que tocar tres lugares:

1. importar `datos`, el módulo que usan las herramientas para leer las transacciones;
2. escribir `errores(ticket)`, que busca el primer rechazo del código más frecuente de esa terminal y lo compara con `desde`;
3. dentro del `while`, justo después de leer `ticket`, llamar a `errores`. Si devuelve algo, se lo pasás al agente como nuevo pedido y volvés a empezar el ciclo sin preguntarle a la persona.

<details><summary>Ver el cambio</summary>

```python
from comun import datos  # noqa: E402                                              # 1. nuevo import


def errores(t: Ticket) -> list[str]:                                               # 2. validación, va antes de `agente = ...`
    rechazos = datos.filtrar(terminal=t.terminal, aprobada="no")
    if not rechazos:
        return [f"la terminal {t.terminal} no existe o no tiene rechazos"]
    codigo = next(iter(datos.contar_por("codigo_respuesta", rechazos)))  # el código de rechazo más frecuente
    primer_dia = min(f["dia"] for f in rechazos if f["codigo_respuesta"] == codigo)
    if t.desde != primer_dia:
        return [f"desde={t.desde}, pero el primer rechazo {codigo} de {t.terminal} es del {primer_dia}"]
    return []


# dentro del while, después de `ticket: Ticket = resultado.structured_output`:
    if problemas := errores(ticket):                                               # 3. validar antes de mostrar
        print("\n\nValidación: " + "; ".join(problemas))
        pedido = "El ticket tiene estos errores, corregilo: " + "; ".join(problemas)
        continue
```
</details>

### 3. Volvé a correr

```powershell
python pasos/06_humano_en_el_medio/agente.py
```

Respondé `o` otra vez. Lo que pasó en las pruebas:

```
Validación: desde=2026-11-01, pero el primer rechazo 58 de C003-T2 es del 2026-11-16
...
  "desde": "2026-11-16",
  "rechazos": 16,
[6 vueltas · 11,604 tokens (caché leída 0) · ≈ US$ 0.0136]
```

Antes eran 4 vueltas. Ahora el agente propone, el código lo rechaza, el agente verifica y vuelve a proponer. La persona recién ve la segunda versión. En cuatro corridas el ticket final tuvo `desde: 2026-11-16`.

### 4. Qué resolvió y qué no

| Campo | Antes | Después |
|---|---|---|
| `desde` | 2026-11-01 (3 de 3 corridas) | 2026-11-16 (4 de 4 corridas) |
| `rechazos` | 16, 19 o 19 | 16 en las 4 corridas, pero nadie lo comprueba |
| Quién lo detectó | nadie | el código |

- **Resuelto:** el error de fecha ya no llega a la persona. La validación es código común: no se cansa y no se equivoca con fechas.
- **No resuelto:** `errores` solo mira la terminal y `desde`. Si el agente se equivoca en `rechazos` o en `prioridad`, nada lo frena. Cada campo que importe necesita su propia comprobación, y la persona sigue siendo la última barrera.
