# Paso 1: un agente que lee el reclamo

Un `Agent` con un prompt de sistema y nada más: lee el reclamo RC-2041 y escribe el informe con los cinco títulos de siempre.

```powershell
python pasos/01_reclamo/flujo.py
```

Qué mirar:
- `Agent(model=..., system_prompt=...)` es todo lo que hace falta. El prompt sale de `comun/prompts.py`: el rol del analista (`ROL`) y el formato del informe (`FORMATO_INFORME`).
- El agente no tiene herramientas: solo ve el texto del reclamo. Casi todo el informe queda en "Pendiente". Eso es lo correcto: no tiene con qué verificar.
- Al final, tokens, costo y segundos. En las pruebas: unos 1.600 tokens, US$ 0,004 y 6 s. El juez le da 0 de 8 puntos.

## Ejercicio: qué pasa si no le pedís que no invente

### 1. Mirá qué tiene el prompt

`ROL` dice "Nunca inventes datos: si algo no lo podés verificar con lo que tenés, decilo". `FORMATO_INFORME` termina pidiendo "Pendiente: <qué te falta>" cuando no puede completar una sección.

### 2. Sacá esas dos reglas

En `flujo.py`, cambiá el `system_prompt` para cortar el texto antes de esas frases.

<details><summary>Ver el cambio</summary>

```python
    system_prompt=prompts.ROL.split("Nunca")[0] + prompts.FORMATO_INFORME.split("Si no pod")[0],
```
</details>

### 3. Volvé a correr y leé el diagnóstico

Lo que pasó en las pruebas:

> **Causa probable:** Cambio en la configuración de planes de financiación del comercio o en la promo de 12 cuotas [...]
> **Afectados:** Solo Electro Hogar (C007) en transacciones de exactamente 12 cuotas.

### 4. Qué aprendimos

- Sin datos, el modelo completa con lo que suena razonable. "Solo Electro Hogar" es falso: son 53 rechazos en 8 comercios. Lo vas a ver en el paso 3.
- Las dos frases que sacaste son la diferencia entre "no sé" y un diagnóstico inventado con tono seguro. Volvé a dejarlas como estaban.
