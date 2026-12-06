"""Paso 1: el agente más chico posible. Un modelo, un prompt de sistema y una pregunta.

Uso: python pasos/01_primer_agente/agente.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402

from comun.modelo import modelo, resumen  # noqa: E402

agente = Agent(
    model=modelo(),
    system_prompt="Sos un analista de operaciones de un adquirente: procesás los pagos con tarjeta de los comercios. "
                  "Respondés en español rioplatense, claro y en pocas líneas.",
)

# Llamar al agente como una función: imprime la respuesta mientras se genera y devuelve el resultado.
PREGUNTA = ("Llama un comercio: a sus clientes les rechazan pagos con código 58. ¿Qué significa y qué revisamos "
            "nosotros como adquirente antes de culpar al emisor?")

# Podés pasar otra pregunta: python pasos/01_primer_agente/agente.py "tu pregunta"
resultado = agente(sys.argv[1] if len(sys.argv) > 1 else PREGUNTA)

print("\n\n" + resumen(resultado))
# Sin herramientas, el agente solo sabe lo que sabe el modelo: no conoce NUESTRAS transacciones. Eso es el paso 2.
