# Paso 10: el agente detrás de una API

FastAPI expone el agente en `POST /investigar` y transmite la investigación con Server-Sent Events mientras ocurre: qué herramientas usa y el informe a medida que lo escribe. Una página HTML mínima lo muestra.

```powershell
python pasos/10_api/app.py
```

Abrí http://127.0.0.1:8000. La página trae cargado el reclamo RC-2041: apretá **Investigar**.

Qué mirar:
- `agente.stream_async(...)` devuelve eventos: `data` (texto que va llegando), mensajes con `toolUse` (herramientas) y `result` (fin, con el uso). `app.py` los traduce a eventos SSE `texto`, `herramienta` y `fin`.
- Se crea un `Agent` (y su cliente MCP) por pedido. Si compartieras uno, todos los usuarios escribirían en la misma conversación.
- Acá usamos un solo agente con todas las herramientas: es más simple de transmitir que un grafo, y con `probar_venta` alcanza.
- `limits={"turns": 30}` evita que un reclamo raro se coma el presupuesto. `Pedido` valida que el reclamo tenga entre 20 y 4.000 caracteres.
- Los errores se mandan como evento `error` a la página, en vez de cortar el stream sin aviso.

En las pruebas: 15 llamadas a herramientas, 56.000 tokens y US$ 0,036.

Lo que falta para producción (fuera del taller): autenticación, límite de pedidos por usuario, correr la investigación en segundo plano para que un corte de conexión no la mate, y registrar el costo de cada pedido.

## Ejercicio: otro reclamo

El agente no está hecho para RC-2041: tiene herramientas para investigar cualquier reclamo sobre la API. Borrá el texto de la página y pegá este:

```
Reclamo RC-2057. Comercio: Estación Ruta 8 (C003). Desde el martes, algunas ventas con American Express
salen rechazadas con 'emisor no disponible'. Con Visa y Mastercard anda bien. No pasa siempre: a veces la
misma tarjeta pasa al segundo intento.
```

<details><summary>Qué encontró en las pruebas</summary>

- 27 rechazos `91` (emisor no disponible), todos con Amex y todos con la versión 1.4.2 en producción, en 8 comercios. Antes del 17/11 no había ninguno.
- La causa: la 1.4.1, que se desplegó junto con la 1.4.2, bajó el tiempo máximo de espera del emisor a 2000 ms, y en el emisor simulado Amex tarda 900 ms más.
- Además mencionó el problema de las 12 cuotas como hallazgo aparte.
- Costó US$ 0,06.
</details>

- **Lo que muestra:** las herramientas buenas sirven para más de un caso. El agente encontró un segundo problema que nadie le había contado.
- **Para pensar:** el "fix" acá no es de código sino de configuración (`TIMEOUT_EMISOR_MS`), y tiene costo: más espera en la terminal. Es una decisión para una persona, como en el paso 8.
