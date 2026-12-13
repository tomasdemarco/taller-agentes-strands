"""Paso 10: el agente detrás de una API. FastAPI + Server-Sent Events para ver la investigación mientras ocurre.

Uso: python pasos/10_api/app.py  y abrí http://127.0.0.1:8000
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

import uvicorn  # noqa: E402
from fastapi import FastAPI  # noqa: E402
from fastapi.responses import FileResponse, StreamingResponse  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402
from strands import Agent  # noqa: E402

from comun import caso, mcp_repo, prompts  # noqa: E402
from comun.modelo import costo, modelo  # noqa: E402
from comun.tools_log import buscar_autorizaciones, contar_autorizaciones, ver_despliegues  # noqa: E402

app = FastAPI(title="Analista de reclamos")
AQUI = pathlib.Path(__file__).parent
GUIA = ("\nAntes de escribir, verificá con las herramientas: impacto en todos los comercios, cuándo empezó y qué se "
        "desplegó, el commit y la línea de código, la regla del funcional. Replicá el error y armá las pruebas del OK "
        "con probar_venta (11, 12 y 13 cuotas, débito en 3 cuotas y moneda EUR).")


class Pedido(BaseModel):
    reclamo: str = Field(min_length=20, max_length=4000)


def nuevo_agente() -> Agent:
    # Un agente por pedido: cada usuario tiene su propia conversación y no se pisan.
    return Agent(model=modelo(cache=True), callback_handler=None,
                 system_prompt=prompts.ROL + prompts.FORMATO_INFORME + GUIA,
                 tools=[buscar_autorizaciones, contar_autorizaciones, ver_despliegues, mcp_repo.cliente()])


def _sse(evento: str, datos: dict) -> str:
    return f"event: {evento}\ndata: {json.dumps(datos, ensure_ascii=False)}\n\n"


@app.get("/")
def pagina():
    return FileResponse(AQUI / "index.html")


@app.get("/reclamo-de-ejemplo")
def reclamo_de_ejemplo() -> dict:
    return {"reclamo": caso.reclamo()}


@app.post("/investigar")
async def investigar(pedido: Pedido):
    agente = nuevo_agente()

    async def eventos():
        try:
            async for ev in agente.stream_async("Atendé este reclamo:\n\n" + pedido.reclamo, limits={"turns": 30}):
                if "data" in ev:
                    yield _sse("texto", {"t": ev["data"]})
                elif "message" in ev and ev["message"]["role"] == "assistant":
                    for b in ev["message"]["content"]:
                        if "toolUse" in b:
                            yield _sse("herramienta", {"nombre": b["toolUse"]["name"], "input": b["toolUse"]["input"]})
                elif "result" in ev:
                    uso = dict(ev["result"].invocation_context.usage)
                    yield _sse("fin", {"tokens": uso.get("totalTokens", 0), "usd": costo(uso)})
        except Exception as e:  # noqa: BLE001 - se lo mostramos a la página en vez de cortar el stream en silencio
            yield _sse("error", {"mensaje": str(e)})

    return StreamingResponse(eventos(), media_type="text/event-stream")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
