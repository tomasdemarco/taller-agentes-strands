"""Paso 9: el agente detrás de una API. FastAPI + Server-Sent Events para ver la respuesta mientras se genera.

Uso: python pasos/09_api/app.py  y abrí http://127.0.0.1:8000
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

import uvicorn  # noqa: E402
from fastapi import FastAPI, Query  # noqa: E402
from fastapi.responses import FileResponse, StreamingResponse  # noqa: E402
from strands import Agent  # noqa: E402

from comun.herramientas import PROMPT_ANALISTA, TODAS  # noqa: E402
from comun.modelo import costo, modelo  # noqa: E402

app = FastAPI(title="Analista de adquirencia")
AQUI = pathlib.Path(__file__).parent


def _sse(evento: str, datos: dict) -> str:
    return f"event: {evento}\ndata: {json.dumps(datos, ensure_ascii=False)}\n\n"


@app.get("/")
def pagina():
    return FileResponse(AQUI / "index.html")


@app.get("/preguntar")
async def preguntar(q: str = Query(min_length=3, max_length=500)):
    # Un agente por pedido: cada usuario tiene su propia conversación y no se pisan.
    agente = Agent(model=modelo(cache=True), tools=TODAS, system_prompt=PROMPT_ANALISTA, callback_handler=None)

    async def eventos():
        try:
            async for ev in agente.stream_async(q, limits={"turns": 12}):
                if "data" in ev:
                    yield _sse("texto", {"t": ev["data"]})
                elif "message" in ev and ev["message"]["role"] == "assistant":
                    for b in ev["message"]["content"]:
                        if "toolUse" in b:
                            yield _sse("herramienta", {"nombre": b["toolUse"]["name"], "input": b["toolUse"]["input"]})
                elif "result" in ev:
                    uso = ev["result"].metrics.accumulated_usage
                    yield _sse("fin", {"tokens": uso.get("totalTokens", 0), "usd": costo(uso)})
        except Exception as e:  # noqa: BLE001 - se lo mostramos a la página en vez de cortar el stream en silencio
            yield _sse("error", {"mensaje": str(e)})

    return StreamingResponse(eventos(), media_type="text/event-stream")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
