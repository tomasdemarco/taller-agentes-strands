# Servicio de autorizaciones: documento funcional

Versión del documento: 1.5 · Responsable: Producto Adquirencia

## Objetivo

El servicio recibe cada venta con tarjeta de los comercios adheridos, aplica las reglas del adquirente y, si las cumple, consulta al emisor de la tarjeta. Devuelve el código de respuesta ISO 8583 (campo 39) que la terminal le muestra al comercio.

## Datos de entrada

| Campo | Descripción |
|---|---|
| `comercio_id` | Comercio adherido, por ejemplo `C007` |
| `terminal_id` | Terminal del comercio, por ejemplo `C007-T1` |
| `marca` | `visa`, `mastercard` o `amex` |
| `producto` | `credito` o `debito` |
| `bin` | Primeros 6 dígitos de la tarjeta |
| `monto` | Importe de la venta, mayor a cero |
| `moneda` | `ARS` o `USD` |
| `cuotas` | Cantidad de cuotas, 1 si es en un pago |
| `modo_ingreso` | `chip`, `contactless`, `qr`, `ecommerce` o `manual` |

## Reglas del adquirente

Se aplican en este orden, antes de consultar al emisor. La primera que no se cumple define el rechazo.

| # | Regla | Si no se cumple |
|---|---|---|
| R1 | La moneda es `ARS` o `USD` | `12` Transacción inválida |
| R2 | El monto no supera $ 5.000.000 | `13` Monto inválido |
| R3 | Las ventas con débito son en un pago | `12` Transacción inválida |
| R4 | Las ventas con crédito se aceptan desde 1 hasta el máximo de cuotas configurado, **inclusive**. Hoy el máximo es 12 | `12` Transacción inválida |

## Consulta al emisor

Si el pedido cumple las reglas, se consulta al emisor y se devuelve su respuesta:

| Código | Significado |
|---|---|
| `00` | Aprobada |
| `05` | No honrar |
| `51` | Fondos insuficientes |
| `54` | Tarjeta vencida |
| `91` | Emisor no disponible: no respondió dentro del tiempo máximo de espera |

El tiempo máximo de espera de la respuesta del emisor es configurable. Un valor más bajo libera antes la terminal, pero aumenta los rechazos `91` con emisores lentos.

## Cambios

- 1.5 (2026-11-12): R4 pasa de una lista fija (1, 3, 6, 12) a un rango con máximo configurable, para habilitar promociones en 2, 9 o 10 cuotas sin tocar código.

## Casos de ejemplo

| Venta | Resultado esperado |
|---|---|
| Crédito, 1 pago, ARS | Se consulta al emisor |
| Crédito, 9 cuotas, ARS | Se consulta al emisor |
| Crédito, 12 cuotas, ARS (el máximo) | Se consulta al emisor |
| Crédito, 13 cuotas | `12` |
| Crédito, 18 cuotas | `12` |
| Débito, 3 cuotas | `12` |
| Moneda EUR | `12` |
