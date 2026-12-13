"""Paso 11: el mismo agente, listo para Amazon Bedrock AgentCore Runtime. Lo corremos local, sin desplegar nada.

AgentCore espera un servidor HTTP en el puerto 8080 con POST /invocations y GET /ping.
BedrockAgentCoreApp (paquete bedrock-agentcore) arma ese servidor: nosotros solo escribimos la función de entrada.

Uso:
  python pasos/11_agentcore/app.py
  y en otra terminal:
  python pasos/11_agentcore/cliente.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from bedrock_agentcore.runtime import BedrockAgentCoreApp  # noqa: E402  # NUEVO
from strands import Agent  # noqa: E402

from comun import mcp_repo, prompts  # noqa: E402
from comun.modelo import costo, modelo  # noqa: E402
from comun.tools_log import buscar_autorizaciones, contar_autorizaciones, ver_despliegues  # noqa: E402

app = BedrockAgentCoreApp()
GUIA = ("\nAntes de escribir, verificá con las herramientas: impacto en todos los comercios, cuándo empezó y qué se "
        "desplegó, el commit y la línea de código, la regla del funcional. Replicá el error y armá las pruebas del OK "
        "con probar_venta (11, 12 y 13 cuotas, débito en 3 cuotas y moneda EUR).")


@app.entrypoint
async def invocar(payload: dict):
    """Recibe el cuerpo del POST /invocations. Como es un generador, la respuesta sale en streaming."""
    reclamo = str(payload.get("reclamo", "")).strip()[:4000]  # validamos la entrada antes de pasársela al agente
    if len(reclamo) < 20:
        yield {"error": "mandá un campo 'reclamo' con al menos 20 caracteres"}
        return
    # Un agente por invocación: en AgentCore cada sesión corre en su propia microVM.
    agente = Agent(model=modelo(cache=True), callback_handler=None,
                   system_prompt=prompts.ROL + prompts.FORMATO_INFORME + GUIA,
                   tools=[buscar_autorizaciones, contar_autorizaciones, ver_despliegues, mcp_repo.cliente()])
    async for ev in agente.stream_async("Atendé este reclamo:\n\n" + reclamo, limits={"turns": 30}):
        if "data" in ev:
            yield {"texto": ev["data"]}
        elif "message" in ev and ev["message"]["role"] == "assistant":
            for b in ev["message"]["content"]:
                if "toolUse" in b:
                    yield {"herramienta": b["toolUse"]["name"]}
        elif "result" in ev:
            uso = dict(ev["result"].invocation_context.usage)
            yield {"fin": {"tokens": uso.get("totalTokens", 0), "usd": costo(uso)}}


if __name__ == "__main__":
    app.run()  # http://127.0.0.1:8080, igual que adentro de AgentCore
