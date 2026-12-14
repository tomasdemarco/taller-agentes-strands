# Paso 9: harness

En los pasos 5 a 7 armamos el grafo a mano: quién investiga qué y en qué orden. [strands-harness](https://pypi.org/project/strands-harness/) arma un `Agent` con piezas ya resueltas, y una de ellas es delegar: el agente decide solo en qué subagentes dividir el trabajo.

```powershell
python pasos/09_harness/flujo.py
```

Prendemos solo:
- `builtin_tools=["subagent"]`: el agente puede delegar una sub-investigación en un agente hijo con contexto limpio. El padre recibe solo la conclusión, no todo lo que el hijo leyó.
- `context_manager="auto"`: recorta y archiva contexto cuando crece.
- `background_tasks=False`: el padre espera a cada subagente antes de seguir.

Y apagamos shell, archivos, memoria, sesión y skills. Cada pieza prendida es un permiso más que le das al modelo.

Qué mirar:
- El prompt (`PLAN`) dice qué frentes hay y le pide delegar cada uno. No dice cómo: el agente arma las tareas. En las líneas grises vas a ver las llamadas a `subagent` y después las de cada hijo (las del padre y las de los hijos salen con la misma etiqueta).
- El padre también investiga: a veces repite consultas que ya hicieron los hijos.
- Al final compara con el paso 7 (si lo corriste): mismo caso y mismas herramientas.
- En las pruebas (cuatro corridas): 7 de 8 puntos, US$ 0,07 a 0,12 y 45 a 58 s. El grafo del paso 7: 8 de 8, US$ 0,05 a 0,08 y unos 30 s.

Sobre `background_tasks`: si lo sacás, el valor por defecto corre los subagentes en segundo plano. Van en paralelo (más rápido), pero el padre pregunta una y otra vez si terminaron (`manage_background_task`), y cada pregunta es una vuelta del modelo. En las pruebas, a veces salió más caro y a veces más barato: depende de cuántas veces pregunte.

## Cuándo conviene

- **Grafo:** cuando sabés de antemano cómo se divide el trabajo. Es más barato, más rápido y más predecible.
- **Harness con subagentes:** cuando no sabés cómo se divide, o cuando cada sub-tarea lee mucho (por ejemplo, recorrer un repo grande) y al padre le alcanza la conclusión.

Regla: medí antes de elegir.

## Ejercicio: ¿cuánto cuesta delegar?

La herramienta `subagent` está disponible, pero que el agente la use depende del prompt.

1. En `flujo.py`, sacá de `PLAN` la frase que le pide delegar.

<details><summary>Ver el cambio</summary>

```python
PLAN = (
    "\nTenés tres frentes para investigar: datos de producción (log y despliegues), código (historial, diffs y "
    "probar_venta) y documento funcional. Con lo que encuentres, armá el informe. Las pruebas para replicar "  # CAMBIO
    "y dar el OK tienen que salir de probar_venta: crédito en 11, 12 y 13 cuotas, débito en 3 cuotas y moneda EUR."
)
```

Antes decía: "Delegá cada frente en un subagente con una tarea concreta y pedile que devuelva solo los hallazgos con sus datos. Con lo que te devuelvan, armá el informe."
</details>

2. Corré y medí con el juez, que cuesta menos de un centavo por informe:

```bash
python pasos/09_harness/flujo.py
python herramientas/evaluar.py 9 --sin-correr
```

Lo que pasó en las pruebas:

| | Con la frase (2 corridas) | Sin la frase (3 corridas) |
|---|---|---|
| Delegaciones | 2 o 3 | 0 |
| Costo | US$ 0,07 a 0,10 | US$ 0,03 a 0,04 |
| Tiempo | 48 a 55 s | 30 a 32 s |
| Puntaje | 7 de 8 | 6 de 8 |

### Qué resolvió y qué no

- **Lo que muestra:** sin la frase, el harness se comporta como un agente común con más herramientas: no delega, cuesta la mitad y tarda menos. Con la frase, cada subagente arranca con su propio contexto y el padre vuelve a leer lo que le devuelven.
- **El punto que se pierde** es el de la prueba que replica el error: sin delegar, el agente puso "12 cuotas: rechaza con código 12 ✓", que describe el error en lugar de dar el resultado esperado (que se apruebe).
- **Para decidir:** un punto más por el doble de costo. En este caso, el grafo del paso 7 saca 8 de 8 con un costo parecido al del harness sin delegar. Por eso conviene medir costo y calidad juntos, no solo uno.
- **No resuelto:** con 2 o 3 corridas por lado, la diferencia de un punto puede ser variación. Para estar seguro: `python herramientas/evaluar.py 9 --veces 3`, con y sin la frase.
