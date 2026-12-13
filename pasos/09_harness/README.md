# Paso 9: harness

En los pasos 5 a 7 armamos el grafo a mano: quién investiga qué y en qué orden. [strands-harness](https://pypi.org/project/strands-harness/) arma un `Agent` con piezas ya resueltas, y una de ellas es delegar: el agente decide solo en qué subagentes dividir el trabajo.

```powershell
python pasos/09_harness/flujo.py
```

Prendemos solo:
- `builtin_tools=["subagent"]`: el agente puede delegar una sub-investigación en un agente hijo con contexto limpio. El padre recibe solo la conclusión, no todo lo que el hijo leyó.
- `context_manager="auto"`: recorta y archiva contexto cuando crece.
- `background_tasks=False`: el padre espera a cada subagente (ver el ejercicio).

Y apagamos shell, archivos, memoria, sesión y skills. Cada pieza prendida es un permiso más que le das al modelo.

Qué mirar:
- El prompt no dice cómo delegar, solo qué frentes hay. En las líneas grises vas a ver las llamadas a `subagent` y después las de cada hijo (las del padre y las de los hijos salen con la misma etiqueta).
- Al final compara con el paso 7 (si lo corriste): mismo caso y mismas herramientas.
- En las pruebas (dos corridas): 7 de 8 puntos, US$ 0,07 a 0,09 y 58 s. El grafo del paso 7: US$ 0,05 a 0,06 y 32 s. El harness no corre los subagentes en paralelo y el padre a veces repite consultas que ya hicieron los hijos.

## Cuándo conviene

- **Grafo:** cuando sabés de antemano cómo se divide el trabajo. Es más barato, más rápido y más predecible.
- **Harness con subagentes:** cuando no sabés cómo se divide, o cuando cada sub-tarea lee mucho (por ejemplo, recorrer un repo grande) y al padre le alcanza la conclusión.

Regla: medí antes de elegir.

## Ejercicio: el costo de una opción por defecto

1. En `flujo.py`, borrá la línea `background_tasks=False,` (el valor por defecto es prender las tareas en segundo plano).
2. Corré.

Lo que pasó en las pruebas (dos corridas): unos 500.000 tokens, US$ 0,16 a 0,19 y 62 s, contra unos 77.000 tokens y US$ 0,07 con la línea.

<details><summary>Por qué</summary>

Con tareas en segundo plano, cada subagente arranca aparte y el padre consulta si terminó con `manage_background_task(mode='get', ...)`. En las líneas grises vas a ver decenas de esas consultas. Cada una es una vuelta del modelo, que vuelve a mandar toda la conversación.
</details>

- **Lo que muestra:** el mismo agente, con una opción distinta, costó más del doble. Las piezas "listas" traen decisiones que conviene mirar.
- **No resuelto:** medimos costo y puntaje, no la variación entre corridas. Con más corridas (`python herramientas/evaluar.py 7 9 --veces 3`) la comparación es más justa.
