# Paso 8: humano en el medio

Ya sabemos qué está mal. Ahora un agente desarrollador **propone** el arreglo y un test. Una persona lo aprueba, lo corrige o lo descarta. Si lo aprueba, código común (**no el agente**) lo aplica en una copia del repo y corre los tests.

```powershell
python pasos/08_humano_en_el_medio/agente.py
```

Si corriste el paso 7, el desarrollador arranca con ese diagnóstico (`salida/paso_07.json`). Si no, investiga solo.

Qué mirar:
- El agente no tiene ninguna herramienta que escriba: solo `leer_archivo`, `buscar_en_repo` y `probar_venta`, por MCP. Lo único que puede hacer es proponer, con `structured_output_model=Cambio`.
- Al aprobar, el código hace dos pruebas en copias temporales:
  1. el test nuevo **sin** el arreglo: tiene que **fallar** (así sabemos que replica el error);
  2. todos los tests **con** el arreglo: tienen que **pasar** (arregla sin romper nada).
- Si las dos salen bien, guarda el cambio en `salida/arreglo.diff`, listo para un merge request. El repo `api-autorizaciones/` no se toca.
- "Corregir" vuelve al mismo agente con tu indicación. Como conserva la conversación, ajusta la propuesta sin empezar de cero.

En las pruebas: el agente propuso cambiar `<` por `<=` y el test `test_venta_en_12_cuotas_se_aprueba`. Sin el arreglo, `1 failed`; con el arreglo, `8 passed`. Costó US$ 0,015.

## Ejercicio: que el código frene una mala propuesta

Una persona puede aprobar un test que no prueba nada sin darse cuenta. El código lo puede comprobar.

1. Corré el paso. Cuando pregunte `[a]probar, [c]orregir, [o]mitir:`, respondé `c` y pedile: `que el test use 11 cuotas`.
2. Aprobá la nueva propuesta con `a`.

Lo que pasó en las pruebas:

```
  Test nuevo SIN el arreglo: pasa  (1 passed, 7 deselected)
  Todos los tests CON el arreglo: pasan  (8 passed)

  Problemas: el test test_venta_en_11_cuotas_se_aprueba pasa sin el arreglo: no replica el error
  ¿Se los paso al agente para que corrija? [s/n]:
```

Con 11 cuotas la venta ya se aprobaba antes del arreglo, así que el test no demuestra nada. Respondé `s` y el agente recibe el problema y propone otra vez.

- **Resuelto:** la persona decide y el código verifica lo que se puede verificar: que el test replique el error y que el arreglo no rompa nada.
- **No resuelto:** que pasen los tests no quiere decir que el cambio sea el correcto. Si el agente propusiera subir `MAX_CUOTAS` a 13, los tests nuevos podrían pasar con un arreglo equivocado. La revisión de la persona sigue siendo necesaria.
