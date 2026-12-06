"""Paso 10: el mismo agente, listo para Amazon Bedrock AgentCore Runtime. Lo corremos local, sin desplegar nada.

AgentCore espera un servidor HTTP en el puerto 8080 con POST /invocations y GET /ping.
BedrockAgentCoreApp (paquete bedrock-agentcore) arma ese servidor: nosotros solo escribimos la función de entrada.

Uso:
  python pasos/10_agentcore/app.py
  y en otra terminal:
  python pasos/10_agentcore/cliente.py "¿Hay alguna terminal con un problema técnico?"
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from bedrock_agentcore.runtime import BedrockAgentCoreApp  # noqa: E402
from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import costo, modelo  # noqa: E402

app = BedrockAgentCoreApp()


@app.entrypoint
async def invocar(payload: dict):
    """Recibe el cuerpo del POST /invocations. Como es un generador, la respuesta sale en streaming."""
    pregunta = str(payload.get("pregunta", "")).strip()[:500]  # validamos la entrada antes de pasarla al agente
    if len(pregunta) < 3:
        yield {"error": "mandá un campo 'pregunta' con al menos 3 caracteres"}
        return
    # Un agente por invocación: en AgentCore cada sesión corre en su propia microVM.
    agente = Agent(model=modelo(cache=True), tools=TODAS, system_prompt=PROMPT_ANALISTA, callback_handler=None)
    async for ev in agente.stream_async(pregunta, limits={"turns": 12}):
        if "data" in ev:
            yield {"texto": ev["data"]}
        elif "result" in ev:
            uso = dict(ev["result"].invocation_context.usage)
            yield {"fin": {"tokens": uso.get("totalTokens", 0), "usd": costo(uso)}}


if __name__ == "__main__":
    app.run()  # http://127.0.0.1:8080, igual que adentro de AgentCore
