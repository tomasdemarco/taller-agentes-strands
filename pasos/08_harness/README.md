# Paso 8: harness

[strands-harness](https://pypi.org/project/strands-harness/) arma un `Agent` con piezas ya resueltas: gestión de contexto, caché, subagentes, shell, edición de archivos, memoria entre sesiones y skills. Con `create_harness(...)` elegís cuáles prender.

```powershell
python pasos/08_harness/agente.py
```

Acá prendemos solo:
- `builtin_tools=["subagent"]`: el agente puede delegar una sub-investigación a un agente hijo con contexto limpio. El padre recibe solo la conclusión, no todo lo que el hijo leyó.
- `context_manager="auto"`: recorta y archiva contexto cuando crece (agrega la herramienta `retrieve_context` para recuperarlo).

Y apagamos shell, web, archivos, memoria, sesión y skills. Cada herramienta prendida es un permiso más que le das al modelo.

## Cuándo conviene

Cada subagente arranca con su propio prompt y sus herramientas. Con datos chicos, como los del taller, eso solo suma costo: lo vas a medir en el ejercicio. Los subagentes convienen cuando cada sub-investigación lee mucho (por ejemplo, recorrer archivos de un repositorio grande) y al padre le alcanza la conclusión. En un caso real así, un plan de desarrollo que lee código bajó de US$ 1,66 a 1,05 con este mismo armado.

Regla: medí antes de prender. El paso 5 te da cómo.

## Ejercicio: no delegar cuando no conviene

### 1. Corré el script y mirá el costo (antes)

```powershell
python pasos/08_harness/agente.py
```

Lo que pasó en las pruebas: el mismo pedido, con el mismo modelo y las mismas herramientas, costó muy distinto.

> === Agent común === [...] `[3 vueltas · 6,764 tokens · ≈ US$ 0.0097]`
>
> === Harness con subagentes === [...] `[4 vueltas · 52,399 tokens (caché leída 4,335) · ≈ US$ 0.0668] (incluye a los subagentes)`
> Delegó 4 veces: una por comercio.

El harness sale unas 7 veces más caro. No es un error: la `PISTA` del prompt le dice que delegue, y cada subagente arranca con su propio prompt y sus herramientas para leer datos que caben en una consulta.

### 2. Sacá la pista

En `agente.py` hay un solo lugar para tocar: la constante `PISTA`, que se suma al prompt del harness. Vaciala (o sacala de `system_prompt=PROMPT_ANALISTA + PISTA`).

<details><summary>Ver el cambio</summary>

```python
PISTA = ""   # CAMBIO: antes era el texto que le pedía delegar en un subagente por comercio
```

La herramienta `subagent` sigue disponible. Lo único que cambió es que el prompt ya no empuja a usarla.
</details>

### 3. Volvé a correr

```powershell
python pasos/08_harness/agente.py
```

Lo que pasó en las pruebas (dos corridas con el cambio):

> Agent común: `[3 vueltas · 6,764 tokens · ≈ US$ 0.0097]`
> Harness: `[3 vueltas · 10,602 tokens · ≈ US$ 0.0138]` y `Delegó 0 veces`
> (segunda corrida: `10,599 tokens · ≈ US$ 0.0138`)

### 4. Qué resolvió y qué no

| | Antes (con pista) | Después (sin pista) |
|---|---|---|
| Delegaciones | 4 | 0 |
| Tokens del harness | 52.399 | 10.602 |
| Costo del harness | US$ 0,0668 | US$ 0,0138 |
| Costo del Agent común | US$ 0,0097 | US$ 0,0097 |

- **Resuelto:** el costo bajó unas 5 veces, a un poco más que el Agent común. El resto de la diferencia (unos 4.000 tokens) es el prompt de las herramientas extra que trae el harness. La lección es medir antes de prender: en datos chicos, los subagentes cuestan más y no aportan.
- **No resuelto:** que sea más barato no quiere decir que sea mejor. Medimos costo, no calidad. En una corrida sin pista, el harness explicó mal el código 58 (decía "sin fondos") porque no llamó a `describir_codigo`. Revisá siempre el contenido, no solo la factura. Y si tu caso lee mucho por cada sub-tarea, la pista sí conviene: ahí volvé a medir.
