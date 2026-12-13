# Paso 2: el agente busca en el log

Le damos una herramienta: `buscar_autorizaciones`, que consulta el log de producción de noviembre (`caso/autorizaciones_noviembre.jsonl`).

```powershell
python pasos/02_buscar_en_el_log/flujo.py
```

Qué mirar:
- La herramienta está en `comun/tools_log.py`. Es una función de Python con `@tool`. El modelo la conoce por su nombre, sus parámetros y su docstring: la docstring es el manual que lee para decidir cómo usarla.
- Las líneas grises muestran cada llamada con sus argumentos. El agente decide solo qué buscar, cuántas veces y cuándo parar: ese es el ciclo del agente.
- La herramienta devuelve el total y hasta 20 ejemplos, no las 1.800 filas. Lo que devuelve una herramienta entra entero al contexto y se paga.
- En las pruebas: US$ 0,05, 15 s y 0 de 8 puntos. Ya confirma el rechazo con datos, pero no puede contar bien ni sabe qué se desplegó.

## Ejercicio: leé el informe como lo leería el juez

Corré el paso y buscá en el diagnóstico:

1. ¿Cuántos rechazos da en total y de dónde saca el número? Con `buscar_autorizaciones` solo ve el `total` de cada búsqueda y algunos ejemplos.
2. ¿Qué fecha de inicio da? En las pruebas dijo "18 de noviembre a las 07:53".
3. ¿Dice qué cambió ese día? No tiene cómo saberlo.

<details><summary>Ver la respuesta</summary>

- El 18/11 07:53 es el primer rechazo de **Electro Hogar**, no el primero de todos: hubo rechazos en otros comercios el 17/11 desde las 08:59. El agente buscó por el comercio que reclamó y generalizó.
- No hay ninguna herramienta que agrupe ni que muestre despliegues. En el paso 3 sumamos las dos.
</details>
