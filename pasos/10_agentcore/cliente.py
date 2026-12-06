"""Cliente del paso 10: manda una pregunta al servidor local (/invocations) y muestra la respuesta mientras llega.

Uso (con app.py corriendo en otra terminal):
  python pasos/10_agentcore/cliente.py "¿Hay alguna terminal con un problema técnico?"
  python pasos/10_agentcore/cliente.py "¿Cómo viene la aprobación?" "Estación Ruta 8"   # comercio opcional
"""
import json
import sys
import urllib.request

pregunta = sys.argv[1] if len(sys.argv) > 1 else "¿Hay alguna terminal con un problema técnico?"
cuerpo = {"pregunta": pregunta}
if len(sys.argv) > 2:
    cuerpo["comercio"] = sys.argv[2]  # campo opcional: el servidor decide qué hace con él
pedido = urllib.request.Request(
    "http://127.0.0.1:8080/invocations",
    data=json.dumps(cuerpo).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(pedido, timeout=300) as respuesta:
    for linea in respuesta:
        linea = linea.decode("utf-8").strip()
        if not linea.startswith("data: "):
            continue
        evento = json.loads(linea[6:])
        if "texto" in evento:
            print(evento["texto"], end="", flush=True)
        elif "fin" in evento:
            print(f"\n\n[{evento['fin']['tokens']:,} tokens · ≈ US$ {evento['fin']['usd']:.4f}]")
        elif "error" in evento:
            print("error:", evento["error"])
