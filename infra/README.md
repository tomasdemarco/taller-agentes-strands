# Acceso a Bedrock para el taller (solo para quien lo da)

Crea en una cuenta de AWS propia un acceso aislado y temporal:

- Un usuario IAM sin consola ni access keys. Su única política permite invocar Claude Haiku 4.5, y solo hasta la fecha de vencimiento (condición `aws:CurrentTime`).
- Una API key de Bedrock de ese usuario, que vence sola a los N días.
- Una alerta de presupuesto de Bedrock que avisa por mail al 50% y al 100% del monto.

Con la key no se puede usar otro modelo ni otro servicio de AWS. Si se filtra, sirve como mucho hasta el vencimiento.

## Crear

Requiere la cuenta con acceso a Claude Haiku 4.5 habilitado en Bedrock y un Python con `boto3` (el AWS CLI todavía no acepta el vencimiento de la key). El script usa, en este orden: el que pases con `-Python`, el `.venv` del repo o el que esté activo.

```powershell
./infra/crear-acceso.ps1 -Email yo@ejemplo.com -Perfil <perfil> -Dias 1
```

Al final imprime la línea `$env:AWS_BEARER_TOKEN_BEDROCK = "..."` para repartir por un canal privado.

## Borrar

```powershell
./infra/borrar-acceso.ps1 -Perfil <perfil>
```

Borra las keys y el stack. Conviene correrlo al terminar el taller aunque la key ya venza sola.

## Costo esperado

Cada participante gasta unos US$ 0,50 si corre los 11 pasos, y alrededor de US$ 1,20 si además hace todos los ejercicios (el más caro es el del paso 9, unos US$ 0,17). Con 20 personas, entre US$ 10 y 25. La alerta por defecto es de US$ 20 al mes: para un grupo grande, pasá `-PresupuestoUsd 40`.
