# Paso 10: listo para AgentCore

[Amazon Bedrock AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-service-contract.html) corre agentes en AWS sin servidores propios. Cada sesión arranca su propia microVM, y se paga por la CPU y la memoria que usa esa sesión: mientras el agente espera la respuesta del modelo, la CPU no se cobra. Con Fargate o EC2, en cambio, se paga todo el tiempo que la máquina está prendida.

Para que AgentCore pueda correr un agente, el agente tiene que ser un servidor HTTP en el puerto 8080 con dos rutas: `POST /invocations` para las preguntas y `GET /ping` para saber si está vivo. `BedrockAgentCoreApp`, del paquete `bedrock-agentcore`, arma ese servidor. Nosotros solo escribimos la función de entrada.

En el taller **no desplegamos nada**: corremos el mismo servidor en nuestra máquina, igual que correría adentro de AgentCore.

```powershell
# Terminal 1
python pasos/10_agentcore/app.py

# Terminal 2 (con el venv activo y la credencial cargada)
python pasos/10_agentcore/cliente.py "¿Hay alguna terminal con un problema técnico?"
```

Qué mirar:
- `@app.entrypoint` recibe el JSON del pedido tal cual. Por eso validamos la entrada antes de pasársela al agente.
- Si la función es un generador (`yield`), la respuesta sale en streaming, igual que en el paso 9.
- Comparalo con el paso 9: el agente es el mismo. Lo único que cambia es el servidor que lo envuelve.
- `http://127.0.0.1:8080/ping` responde `{"status": "Healthy"}`. AgentCore usa esa ruta para saber si el contenedor está listo.

Para desplegarlo de verdad hacen falta una imagen de contenedor en ECR, un rol IAM y crear el runtime (`aws bedrock-agentcore-control create-agent-runtime`). Eso queda fuera del taller.

## Ejercicio: validar el campo `comercio`

El cliente ya acepta un segundo argumento opcional que viaja en el pedido como `comercio`. El servidor todavía no lo mira.

### 1. Mandá un comercio y mirá qué pasa (antes)

Con `app.py` corriendo en la terminal 1, en la terminal 2:

```powershell
python pasos/10_agentcore/cliente.py "¿Cuántas transacciones rechazadas hay y cuál es el código de rechazo más frecuente? Respondé en dos líneas." "Estación Ruta 8"
python pasos/10_agentcore/cliente.py "<la misma pregunta>" "Estacion Ruta 9"
```

Lo que pasó en las pruebas: las dos respuestas fueron idénticas.

> Hay 86 transacciones rechazadas en total. El código más frecuente es el "05" con 25 rechazos [...]

El servidor ignora el campo. Con "Estación Ruta 8" esperábamos 25 rechazos y el código 58 (16 casos), y recibimos el total de los 10 comercios. Con un comercio que no existe, nadie avisa: el agente contesta igual, así que el que llama cree que obtuvo un dato del comercio que pidió.

### 2. Leé, validá y usá el campo

En `invocar` de `app.py` hay que tocar tres cosas, y alcanza con agregar `from comun import datos` arriba:

1. leer `comercio` del `payload`, recortado, como ya se hace con `pregunta`;
2. comprobar que exista en los datos. Si no, devolver un `error` que liste los válidos;
3. si existe, anteponer a la pregunta que responda solo sobre ese comercio.

<details><summary>Ver el cambio</summary>

```python
from comun import datos  # noqa: E402   (junto a los otros imports)

# dentro de invocar(), después de validar la pregunta:
comercio = str(payload.get("comercio", "")).strip()[:100]                       # 1. leer el campo
if comercio:
    validos = {c.lower(): c for c in datos.contar_por("comercio", list(datos.transacciones()))}
    if comercio.lower() not in validos:                                          # 2. validar contra los datos
        yield {"error": f"comercio desconocido: {comercio!r}. Válidos: {sorted(validos.values())}"}
        return
    pregunta = f"Respondé solo sobre el comercio '{validos[comercio.lower()]}'. {pregunta}"   # 3. acotar
```

El texto que llega en el pedido nunca entra al prompt tal cual: entra el nombre canónico que sale de los datos.
</details>

### 3. Volvé a correr

Reiniciá `app.py` y repetí las dos llamadas.

Lo que pasó en las pruebas:

> "Estación Ruta 8": Hay 25 transacciones rechazadas en Estación Ruta 8. El código de rechazo más frecuente es el 58 con 16 rechazos.
>
> "Estacion Ruta 9": error: comercio desconocido: 'Estacion Ruta 9'. Válidos: ['Café del Puerto', 'Electro Hogar', 'Estación Ruta 8', 'Farmacia Central', 'Kiosco 24', [...]]

Sin el campo, todo sigue igual que antes (86 rechazos, código 05).

### 4. Qué resolvió y qué no

| Pedido | Antes | Después | Dato real |
|---|---|---|---|
| "Estación Ruta 8" | 86 rechazos, código 05 | 25 rechazos, código 58 (16) | 25 y 16 |
| "Estacion Ruta 9" | respuesta global, sin aviso | error con la lista de válidos | no existe |
| sin comercio | 86 rechazos, código 05 | igual | 86 y 25 |

- **Resuelto:** el campo se usa, y un valor inválido se rechaza con un mensaje que dice cuáles sirven. El agente nunca ve un nombre que no salga de los datos.
- **No resuelto:** acotar con una frase en el prompt es una instrucción, no un filtro. Acá el modelo la respetó, pero no está garantizado. Para garantizarlo, las herramientas tendrían que recibir el comercio fijo desde el código. Y el nombre tiene que coincidir sin tildes cambiadas: "Estacion Ruta 8" también da error.
