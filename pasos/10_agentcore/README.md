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

## Ejercicio

Agregá un campo opcional `comercio` al pedido. Si viene, el agente tiene que responder solo sobre ese comercio.

<details><summary>Solución</summary>

```python
comercio = str(payload.get("comercio", "")).strip()[:100]
if comercio:
    pregunta = f"Respondé solo sobre el comercio '{comercio}'. {pregunta}"
```

Y en el cliente: `data=json.dumps({"pregunta": pregunta, "comercio": "Estación Ruta 8"})`. Fijate que el texto que llega del pedido termina dentro del prompt: en un servicio real, validá que el comercio exista (por ejemplo, con `datos.filtrar(comercio=...)`) antes de usarlo.
</details>
