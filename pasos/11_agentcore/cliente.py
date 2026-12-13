"""Cliente del paso 11: manda el reclamo al servidor local (/invocations) y muestra la respuesta mientras llega.

Uso (con app.py corriendo en otra terminal):
  python pasos/11_agentcore/cliente.py                      # el reclamo RC-2041
  python pasos/11_agentcore/cliente.py "texto del reclamo"   # otro reclamo
"""
import json
import pathlib
import sys
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parents[2]
reclamo = sys.argv[1] if len(sys.argv) > 1 else (RAIZ / "caso" / "reclamo-RC-2041.md").read_text(encoding="utf-8")
pedido = urllib.request.Request(
    "http://127.0.0.1:8080/invocations",
    data=json.dumps({"reclamo": reclamo}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(pedido, timeout=300) as respuesta:
    en_texto = False  # para cortar la línea antes de mostrar una herramienta
    for linea in respuesta:
        linea = linea.decode("utf-8").strip()
        if not linea.startswith("data: "):
            continue
        evento = json.loads(linea[6:])
        if "texto" in evento:
            print(evento["texto"], end="", flush=True)
            en_texto = True
        elif "herramienta" in evento:
            print(("\n" if en_texto else "") + f"\033[90m  → {evento['herramienta']}\033[0m", flush=True)
            en_texto = False
        elif "fin" in evento:
            print(f"\n\n[{evento['fin']['tokens']:,} tokens · ≈ US$ {evento['fin']['usd']:.4f}]")
        elif "error" in evento:
            print("error:", evento["error"])
