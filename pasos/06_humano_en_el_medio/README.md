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

## Ejercicio

Antes de mostrar el ticket, validá con código que tenga sentido: que la terminal exista y que el día `desde` coincida con el primer rechazo de esa terminal. Si no pasa, devolvéselo al agente sin preguntarte.

<details><summary>Solución</summary>

```python
from comun import datos

def errores(t: Ticket) -> list[str]:
    rechazos = datos.filtrar(terminal=t.terminal, aprobada="no")
    if not rechazos:
        return [f"la terminal {t.terminal} no existe o no tiene rechazos"]
    codigo = next(iter(datos.contar_por("codigo_respuesta", rechazos)))  # el código de rechazo más frecuente
    primer_dia = min(f["dia"] for f in rechazos if f["codigo_respuesta"] == codigo)
    if t.desde != primer_dia:
        return [f"desde={t.desde}, pero el primer rechazo {codigo} de {t.terminal} es del {primer_dia}"]
    return []

# dentro del while, antes del input():
if problemas := errores(ticket):
    pedido = "El ticket tiene estos errores, corregilo: " + "; ".join(problemas)
    continue
```

Con esto el ejemplo de arriba se corrige solo. Las validaciones de código son baratas y no se equivocan: ponelas antes que la revisión humana.
</details>
