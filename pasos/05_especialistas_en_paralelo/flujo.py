"""Paso 5: tres especialistas investigan en paralelo y un cuarto agente cruza lo que encontraron.

    datos ─────┐
    código ────┼──> integrador (devuelve el Informe como objeto)
    funcional ─┘

Uso: python pasos/05_especialistas_en_paralelo/flujo.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from strands import Agent  # noqa: E402
from strands.multiagent import GraphBuilder  # noqa: E402  # NUEVO

from comun import caso, prompts  # noqa: E402
from comun.informe import Informe, a_secciones  # noqa: E402  # NUEVO
from comun.modelo import modelo  # noqa: E402
from comun.salida import Corrida, mostrar_actividad  # noqa: E402
from comun.tools_log import buscar_autorizaciones, contar_autorizaciones, ver_despliegues  # noqa: E402
from comun.tools_repo import buscar_en_repo, leer_archivo, leer_funcional, ver_commit, ver_historial  # noqa: E402

corrida = Corrida(5, "tres especialistas en paralelo y un integrador")


def especialista(nombre: str, tarea: str, tools: list) -> Agent:  # NUEVO: cada uno con sus tools y su contexto
    return Agent(name=nombre, model=modelo(temperatura=0), tools=tools, hooks=[mostrar_actividad(nombre)],
                 callback_handler=None,
                 system_prompt=prompts.ROL + "\n" + tarea + "\nRespondé con hallazgos concretos y los datos que los "
                                                           "respaldan, en viñetas. No escribas el informe completo.")


datos = especialista("datos", "Sos el especialista en datos de producción. Trabajá siempre sobre todos los "
                     "comercios, no solo el que reclamó. Verificá: (1) cuántos rechazos hay y en qué comercios, "
                     "(2) el día del primer rechazo, agrupando por dia sin filtrar por comercio, (3) qué se desplegó "
                     "justo antes, con la fecha y hora del despliegue, (4) otros efectos del despliegue: contá por "
                     "codigo_respuesta con version_api=1.4.0 y con version_api=1.4.2, y si aparece un código que antes "
                     "no estaba además del 12, contalo por marca. Reportalo como hallazgo aparte.",
                     [buscar_autorizaciones, contar_autorizaciones, ver_despliegues])
codigo = especialista("código", "Sos el especialista en código. Con el historial y los diffs de la API: qué commit "
                      "cambió el manejo de cuotas, en qué archivo y cuál es la condición exacta que rechaza.",
                      [ver_historial, ver_commit, leer_archivo, buscar_en_repo])
funcional = especialista("funcional", "Sos el especialista funcional. Reportá solo lo que dice el documento "
                         "funcional: la regla que aplica a las cuotas, citada textual con su id, y el resultado "
                         "esperado para 1, 11, 12 y 13 cuotas. No supongas configuraciones ni causas: eso no es tu tarea.",
                         [leer_funcional])
integrador = Agent(
    name="integrador", model=modelo(), callback_handler=None,
    system_prompt=prompts.ROL + "\nRecibís lo que encontraron tres especialistas (datos, código y funcional) sobre un "
                  "reclamo. Cruzalos y armá el informe completo. Usá solo lo que ellos verificaron. Si se contradicen, "
                  "quedate con lo que esté respaldado por datos del log o por el código.",
    structured_output_model=Informe,  # NUEVO: el resultado es un objeto, no texto
)

grafo = GraphBuilder()  # NUEVO: los tres arrancan a la vez; el integrador espera a los tres
grafo.add_node(integrador, "integrador")
for nodo in (datos, codigo, funcional):
    grafo.add_node(nodo, nodo.name)
    grafo.set_entry_point(nodo.name)
    grafo.add_edge(nodo.name, "integrador")

resultado = grafo.build()("Reclamo a investigar:\n\n" + caso.reclamo())
corrida.sumar(resultado)
informe: Informe = resultado.results["integrador"].result.structured_output
corrida.terminar(a_secciones(informe))
