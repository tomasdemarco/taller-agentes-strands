# Paso 4: el agente también lee el código y el historial de git

Sumamos las herramientas de solo lectura sobre el repo de la API (`comun/tools_repo.py`): listar y leer archivos, buscar texto, ver el historial de git y el diff de un commit.

```powershell
python pasos/04_codigo_y_funcional/flujo.py
```

Qué mirar:
- Todas las herramientas del repo trabajan dentro de `api-autorizaciones/` y ninguna escribe. `_ruta_segura` rechaza rutas como `../../`. Darle a un agente acceso de lectura acotado es una decisión de diseño, no un detalle.
- Con el historial y `ver_commit`, el agente encuentra el commit que cambió las cuotas y la línea `if not 1 <= pedido.cuotas < config.MAX_CUOTAS`.
- Un solo agente con 8 herramientas: el prompt de sistema, las herramientas y todo lo que leyó viajan en cada vuelta. Mirá cómo sube el costo.
- En las pruebas: US$ 0,07, 20 s y 5 de 8 puntos. Encuentra la causa y el fix, pero no cita la regla R4 del documento funcional y sigue errando la fecha de inicio.

## Ejercicio: que lea el documento funcional

El paso tiene `leer_archivo`, así que podría leer `docs/funcional.md`, pero no siempre lo hace. Hay una herramienta específica para eso que todavía no le dimos.

1. Corré el paso y buscá "R4" en el informe.
2. Sumá `leer_funcional` al import y a la lista de `tools`.

<details><summary>Ver el cambio</summary>

```python
from comun.tools_repo import (  # noqa: E402
    buscar_en_repo,
    leer_archivo,
    leer_funcional,   # NUEVO
    listar_archivos,
    ver_commit,
    ver_historial,
)
...
    tools=[buscar_autorizaciones, contar_autorizaciones, ver_despliegues,
           listar_archivos, leer_archivo, buscar_en_repo, ver_historial, ver_commit, leer_funcional],
```
</details>

3. Volvé a correr.

Lo que pasó en las pruebas: en 2 corridas con el cambio, el informe citó R4 las dos veces. El puntaje total quedó en 4 y 5 de 8, porque otros puntos se movieron.

- **Resuelto:** una herramienta con nombre y docstring claros ("lee el documento funcional") se usa más que una genérica (`leer_archivo`).
- **No resuelto:** un agente que hace todo junto es inestable: mejora en un punto y pierde en otro. En el paso 5 lo dividimos en especialistas.
