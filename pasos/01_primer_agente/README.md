# Paso 1: el primer agente

Un `Agent` de Strands con un modelo de Bedrock y un prompt de sistema. Todavía no tiene herramientas, así que solo sabe lo que sabe el modelo.

```powershell
python pasos/01_primer_agente/agente.py
```

Qué mirar:
- `Agent(model=..., system_prompt=...)`: el prompt de sistema define el rol y el tono.
- Llamar `agente("...")` imprime la respuesta mientras se genera y devuelve un `AgentResult`.
- La última línea muestra vueltas, tokens y costo. Una pregunta así cuesta alrededor de un décimo de centavo de dólar.

## Ejercicio: darle datos al agente

### 1. Preguntale por nuestras transacciones (antes)

El script acepta una pregunta como argumento:

```powershell
python pasos/01_primer_agente/agente.py "¿Cuántos rechazos con código 58 tuvo Estación Ruta 8 en noviembre? Decime la terminal y desde qué día."
```

Lo que pasó en las pruebas (2 corridas, mismo resultado):

> No tengo acceso a bases de datos de transacciones ni información específica sobre rechazos de comercios. Para eso necesitás: consultar tu plataforma de reporting, contactar al área de Soporte [...]

El agente no inventa, pero tampoco sirve: no conoce nuestras transacciones, y nos manda a pedirle el dato a otra área cuando el adquirente somos nosotros.

### 2. Pasale los datos en el prompt

En `agente.py`, armá un texto con los rechazos de la terminal C003-T2 y metelo en el prompt de sistema. Hay que tocar tres lugares:

1. el import de `datos`, que lee el CSV de transacciones;
2. las líneas con los rechazos, una por transacción;
3. el `system_prompt`, para que el agente los vea y sepa qué hacer con lo que no está.

<details><summary>Ver el código completo</summary>

```python
from comun import datos  # noqa: E402                                                         # 1. import
from comun.modelo import modelo, resumen  # noqa: E402

# 2. los datos que le damos al agente: 19 líneas, una por rechazo
rechazos = datos.filtrar(terminal="C003-T2", aprobada="no")
lineas = "\n".join(f"{t['fecha']} {t['terminal']} {t['modo_ingreso']} código {t['codigo_respuesta']}" for t in rechazos)

agente = Agent(
    model=modelo(),
    system_prompt="Sos un analista de operaciones de un adquirente: procesás los pagos con tarjeta de los comercios. "
                  "Respondés en español rioplatense, claro y en pocas líneas.\n"
                  f"Rechazos de la terminal C003-T2 (Estación Ruta 8):\n{lineas}\n"             # 3. los datos en el prompt
                  "Si te preguntan algo que no está en esos datos, decí que no lo tenés.",      # 3. qué hacer si falta
)
```
</details>

### 3. Volvé a preguntar

```powershell
python pasos/01_primer_agente/agente.py "¿Cuántos rechazos con código 58 tuvo Estación Ruta 8 en noviembre? Decime la terminal y desde qué día."
```

Lo que pasó en las pruebas (3 corridas):

> La terminal C003-T2 de Estación Ruta 8 tuvo **16 rechazos con código 58** en noviembre, todos por contactless. Arrancaron el **16 de noviembre** a las 09:35 y se extendieron hasta el 29 de noviembre.

Después probamos con un comercio que no está en los datos:

```powershell
python pasos/01_primer_agente/agente.py "¿Cuántos rechazos tuvo Café del Puerto en noviembre?"
```

> No tengo esa información. Los datos que manejo son de rechazos por terminal (C003-T2 en Estación Ruta 8), no por comercio. [...]

### 4. Qué resolvió y qué no

| Dato | Antes | Después | Real |
|---|---|---|---|
| Rechazos con código 58 | "no tengo acceso" | 16, 15 y 16 (3 corridas) | **16** |
| Terminal y modo de ingreso | no sabe | C003-T2, contactless | C003-T2, contactless |
| Primer día | no sabe | 16 de noviembre | 2026-11-16 |
| Café del Puerto | no sabe | "no tengo esa información" | no está en el prompt |

- **Resuelto:** con los datos delante, el agente responde sobre nuestras transacciones. La última línea del prompt hace que diga "no lo tengo" cuando falta el dato, en vez de adivinar.
- **No resuelto, contar:** en una de las 3 corridas contó 15 en vez de 16. El modelo cuenta líneas de texto y a veces se equivoca.
- **No resuelto, escala:** pegamos 19 líneas a mano y solo de una terminal. Las 600 transacciones no entran con comodidad en el prompt, y cada pregunta pagaría ese texto de nuevo.

En el paso 2 el agente consulta los datos con una herramienta: pide solo lo que necesita, sobre cualquier comercio.
