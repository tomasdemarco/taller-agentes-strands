# Paso 3: el agente cuenta con código y ve los despliegues

Sumamos dos herramientas: `contar_autorizaciones` (agrupa el log por un campo, con filtros) y `ver_despliegues` (qué se subió a producción y cuándo).

```powershell
python pasos/03_contar_y_despliegues/flujo.py
```

Qué mirar:
- Contar lo hace el código, no el modelo. Un modelo que suma ejemplos a ojo se equivoca; uno que llama a una función que cuenta, no. La docstring de `contar_autorizaciones` lo dice: "es la mejor para cualquier número que vayas a informar".
- Ahora aparece el impacto real: no es solo Electro Hogar.
- Sigue sin ver el código de la API, así que la causa y el fix quedan pendientes.
- En las pruebas: US$ 0,04, 15 s y 2 de 8 puntos (confirma el problema y da el impacto: 53 rechazos, 15 de Electro Hogar).

## Ejercicio: ¿cuándo empezó?

El despliegue de la 1.4.2 fue el 17/11 a las 05:10. Corré el paso y fijate qué fecha de inicio da el informe.

En las pruebas dijo "18 de noviembre a las 07:53", y el juez no le dio el punto del inicio. Mirá en las líneas grises qué filtros usó para buscar el primer rechazo.

<details><summary>Ver la respuesta</summary>

- El primer rechazo de **todos** los comercios es del 17/11 a las 08:59. El 18/11 07:53 es el primero de Electro Hogar: el agente filtró por el comercio que reclamó.
- Lo comprobás con la herramienta, como lo haría el agente: `contar_autorizaciones(agrupar_por="dia", cuotas="12", codigo_respuesta="12")` da 2 rechazos el 17/11.
- Probamos agregarle al prompt "contá por día sin filtrar por comercio" y lo corrigió en 1 de 2 corridas: una instrucción suelta en un prompt largo no alcanza. En el paso 5 lo resolvemos dándole esa tarea a un especialista con un prompt corto y concreto.
</details>
