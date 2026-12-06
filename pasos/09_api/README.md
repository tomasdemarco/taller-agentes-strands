# Paso 9: el agente detrás de una API

FastAPI expone el agente en `GET /preguntar?q=...` y transmite la respuesta con Server-Sent Events mientras se genera. Una página HTML mínima la muestra.

```powershell
python pasos/09_api/app.py
```

Abrí http://127.0.0.1:8000 y preguntá.

Qué mirar:
- `agente.stream_async(...)` devuelve eventos: `data` (texto que va llegando), mensajes con `toolUse` (herramientas) y `result` (fin, con el uso).
- Se crea un `Agent` por pedido. Si compartieras uno, todos los usuarios escribirían en la misma conversación.
- `limits={"turns": 12}` evita que una pregunta rara se coma el presupuesto.
- Los errores se mandan como evento `error` a la página, en vez de cortar el stream sin aviso.

Lo que falta para producción (fuera del alcance del taller): autenticación, límite de pedidos por usuario, correr la investigación en segundo plano para que un corte de conexión no la mate, y registrar costo por pedido.

## Ejercicio

Agregá un botón "Detener" que corte la respuesta.

<details><summary>Solución</summary>

Del lado de la página alcanza con `fuente.close()`: el navegador cierra la conexión y Starlette cancela el generador, lo que corta `stream_async`.

```html
<button type="button" onclick="fuente && fuente.close(); document.getElementById('pie').textContent='detenido'">Detener</button>
```

Si la investigación corre en segundo plano (como en un servicio real), cerrar la conexión no la corta: hace falta un endpoint `POST /cancelar/{id}` que active un `threading.Event` y pasarlo como `cancel_signal` a la llamada del agente.
</details>
