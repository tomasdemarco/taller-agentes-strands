# API de autorizaciones (ficticia)

Servicio de ejemplo para el taller: recibe una venta con tarjeta, aplica las reglas del adquirente, consulta a un emisor simulado y devuelve el código de respuesta ISO 8583.

No es código real ni procesa tarjetas reales.

## Correrla (opcional)

El taller no necesita que la API esté corriendo: el agente lee el código, el log y el historial. Si querés probarla a mano:

```powershell
cd api-autorizaciones
python -m uvicorn app.main:app --port 8001
```

Y abrí http://127.0.0.1:8001/docs para mandar pedidos desde el navegador.

## Tests

```powershell
cd api-autorizaciones
python -m pytest -q
```
