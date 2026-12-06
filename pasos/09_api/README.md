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

## Ejercicio: mostrar el error de validación en la página

### 1. Mandá una pregunta demasiado corta (antes)

`preguntar` exige `q` de 3 a 500 caracteres. Con el servidor corriendo, pedí una pregunta de 2 letras:

```powershell
curl.exe -i "http://127.0.0.1:8000/preguntar?q=ab"
```

Lo que pasó en las pruebas:

> HTTP/1.1 422 Unprocessable Content
> content-type: application/json
> {"detail":[{"type":"string_too_short", [...] "msg":"String should have at least 3 characters"}]}

FastAPI rechaza el pedido antes de llegar a nuestra función, con una respuesta JSON y no un stream. `EventSource` solo acepta `text/event-stream`: ante cualquier otra respuesta dispara `error` sin datos y no deja leer el cuerpo. En la página, escribí `ab` en el campo y apretá Preguntar: el pie dice "se cortó la conexión", como si el servidor se hubiera caído. (Este paso lo verificamos con `curl`, no con un navegador automatizado. El comportamiento de `EventSource` es el del estándar.)

### 2. Mové la validación adentro del stream

En `app.py` hay que tocar dos lugares:

1. el parámetro `q`: sacarle `min_length=3`, así FastAPI deja pasar el pedido;
2. el inicio de `eventos()`: si la pregunta es corta, mandar un evento `error` y terminar. La página ya sabe mostrar ese evento.

<details><summary>Ver el cambio</summary>

```python
@app.get("/preguntar")
async def preguntar(q: str = Query(max_length=500)):         # 1. sin min_length
    agente = Agent(model=modelo(cache=True), tools=TODAS, system_prompt=PROMPT_ANALISTA, callback_handler=None)

    async def eventos():
        if len(q.strip()) < 3:                                # 2. validamos acá, dentro del stream
            yield _sse("error", {"mensaje": "escribí una pregunta de al menos 3 caracteres"})
            return
        try:
            ...  # el resto queda igual
```
</details>

### 3. Volvé a probar

Reiniciá el servidor y repetí:

```powershell
curl.exe -i "http://127.0.0.1:8000/preguntar?q=ab"
```

Lo que pasó en las pruebas (también con `q=%20%20`, dos espacios):

> HTTP/1.1 200 OK
> content-type: text/event-stream; charset=utf-8
>
> event: error
> data: {"mensaje": "escribí una pregunta de al menos 3 caracteres"}

Ahora la respuesta es un stream con un evento `error`, que la página ya maneja: el pie muestra "error: escribí una pregunta de al menos 3 caracteres".

### 4. Qué resolvió y qué no

| | Antes | Después |
|---|---|---|
| Estado HTTP de `q=ab` | 422, JSON | 200, `text/event-stream` |
| Lo que ve el usuario | "se cortó la conexión" | el mensaje de validación |
| `q=  ` (dos espacios) | 422 | evento `error` (ahora se recorta con `strip()`) |

- **Resuelto:** el usuario sabe qué hizo mal. El error de validación llega por el mismo canal que el resto de los eventos.
- **No resuelto:** cualquier otro 4xx o 5xx (por ejemplo un `q` de más de 500 caracteres, que sigue dando 422) cae en el mismo "se cortó la conexión". También falta un botón "Detener": `fuente.close()` cierra la conexión del lado de la página, pero no lo probamos acá. Dejalo como práctica.
