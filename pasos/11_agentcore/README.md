# Paso 11: listo para AgentCore

[Amazon Bedrock AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-service-contract.html) corre agentes en AWS sin servidores propios. Cada sesión arranca en su propia microVM, aislada de las demás, y se paga por la CPU y la memoria que usa esa sesión: mientras el agente espera la respuesta del modelo, la CPU no se cobra. Con Fargate o EC2, en cambio, se paga todo el tiempo que la máquina está prendida.

Para que AgentCore pueda correr un agente, el agente tiene que ser un servidor HTTP en el puerto 8080 con dos rutas: `POST /invocations` para los pedidos y `GET /ping` para saber si está vivo. `BedrockAgentCoreApp`, del paquete `bedrock-agentcore`, arma ese servidor. Nosotros solo escribimos la función de entrada.

En el taller **no desplegamos nada**: corremos el mismo servidor en nuestra máquina, igual que correría adentro de AgentCore.

```powershell
# Terminal 1
python pasos/11_agentcore/app.py

# Terminal 2 (con el venv activo y la credencial cargada)
python pasos/11_agentcore/cliente.py
```

Qué mirar:
- Compará `app.py` con el paso 10: el agente es el mismo. Lo único que cambia es el servidor que lo envuelve.
- `@app.entrypoint` recibe el JSON del pedido tal cual, sin validación previa. Por eso validamos `reclamo` antes de pasárselo al agente: `python pasos/11_agentcore/cliente.py "corto"` devuelve un error.
- Si la función es un generador (`yield`), la respuesta sale en streaming.
- http://127.0.0.1:8080/ping responde `{"status": "Healthy", ...}`. AgentCore usa esa ruta para saber si el contenedor está listo.

En las pruebas: 51.000 tokens y US$ 0,035.

## Qué haría falta para desplegarlo

Queda fuera del taller, pero son estos pasos:

1. Una imagen de contenedor (ARM64) con el código y `requirements.txt`, subida a ECR.
2. Un rol IAM que AgentCore asume, con permiso para invocar el modelo en Bedrock.
3. Crear el runtime: `aws bedrock-agentcore-control create-agent-runtime` (o el kit `bedrock-agentcore-starter-toolkit`).
4. Llamarlo con `InvokeAgentRuntime` del SDK en lugar de `http://127.0.0.1:8080`.

El servidor MCP del paso 7 viaja dentro del mismo contenedor: el cliente lo arranca como proceso local, igual que en tu máquina.

## Ejercicio: el segundo reclamo por AgentCore

Mandá el reclamo RC-2057 del paso 10 como argumento:

```powershell
python pasos/11_agentcore/cliente.py "Reclamo RC-2057. Comercio: Estación Ruta 8 (C003). Desde el martes, algunas ventas con American Express salen rechazadas con 'emisor no disponible'. Con Visa y Mastercard anda bien."
```

Debería llegar al mismo diagnóstico que en el paso 10: los rechazos `91` de Amex por el tiempo de espera de 2000 ms de la 1.4.1. Es el mismo agente con otro envoltorio.

- **Lo que muestra:** pasar de "corre en mi máquina" a "corre en AWS" no obliga a reescribir el agente. Cambia el servidor y la forma de llamarlo.
- **No resuelto:** acá no hay autenticación ni sesiones. En AgentCore, la identidad del que llama y el id de sesión llegan en cada pedido, y la memoria entre sesiones es otro servicio (AgentCore Memory).
