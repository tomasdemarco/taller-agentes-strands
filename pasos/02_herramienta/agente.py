"""Paso 2: una herramienta. El agente decide cuándo llamarla y con qué argumentos.

La docstring y los tipos de la función son lo que el modelo lee para saber qué hace y cómo usarla.

Uso: python pasos/02_herramienta/agente.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent, tool  # noqa: E402

from comun import datos  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402


@tool
def buscar_transacciones(marca: str = "", modo_ingreso: str = "", codigo_respuesta: str = "", limite: int = 20) -> str:
    """Busca transacciones de pago. Los filtros vacíos no filtran.

    Args:
        marca: visa, mastercard, amex o cabal.
        modo_ingreso: chip, contactless, ecommerce, qr o manual.
        codigo_respuesta: "00" aprobada, "05" no honrar, "14" tarjeta inválida, "51" fondos insuficientes,
            "54" vencida, "91" emisor no disponible.
        limite: cuántas transacciones devolver como ejemplo (máximo 50).
    """
    filas = datos.filtrar(marca=marca, modo_ingreso=modo_ingreso, codigo_respuesta=codigo_respuesta)
    return json.dumps({"total": len(filas), "ejemplos": filas[:max(1, min(limite, 50))]}, ensure_ascii=False)


agente = Agent(
    model=modelo(),
    tools=[buscar_transacciones],
    system_prompt="Sos un analista de pagos con tarjeta. Usá las herramientas para responder con datos. "
                  "Respondés en español rioplatense, en pocas líneas.",
)

resultado = agente("¿Cuántas transacciones de Mastercard se rechazaron por fondos insuficientes? Dame 3 ejemplos.")
print("\n\n" + resumen(resultado))

# Para ver qué herramientas llamó y con qué argumentos:
for mensaje in agente.messages:
    for bloque in mensaje["content"]:
        if "toolUse" in bloque:
            print("herramienta:", bloque["toolUse"]["name"], bloque["toolUse"]["input"])
