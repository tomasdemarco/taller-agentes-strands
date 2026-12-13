"""Paso 8: humano en el medio. El agente PROPONE el arreglo, una persona lo aprueba y el código lo APLICA y lo prueba.

El agente no tiene ninguna herramienta que escriba. Si la persona aprueba, código común (no el agente) aplica el cambio
en una copia del repo de la API y corre los tests: primero el test nuevo sin el arreglo (tiene que fallar, así sabemos
que replica el error) y después todo con el arreglo (tiene que pasar). El repo original no se toca.

Uso: python pasos/08_humano_en_el_medio/agente.py
"""
import difflib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from pydantic import BaseModel, Field  # noqa: E402
from strands import Agent  # noqa: E402

from comun import caso, mcp_repo, prompts  # noqa: E402
from comun.modelo import modelo, resumen  # noqa: E402
from comun.salida import FIN, GRIS, NEGRITA, mostrar_actividad  # noqa: E402


class Cambio(BaseModel):
    """Arreglo propuesto para el repo de la API."""
    archivo: str = Field(description="Ruta del archivo a cambiar, relativa al repo, por ejemplo app/reglas.py")
    texto_actual: str = Field(description="La línea o líneas exactas que hay hoy en el archivo, copiadas tal cual")
    texto_nuevo: str = Field(description="Cómo tienen que quedar esas líneas")
    test: str = Field(description="Una función de pytest nueva, completa, que falla hoy y pasa con el arreglo. "
                                  "Usa la función autorizar(**cambios) que ya existe en tests/test_autorizaciones.py")
    explicacion: str = Field(description="Por qué este cambio arregla el reclamo, en dos o tres líneas")


def diagnostico_previo() -> str:
    """Lo que encontró el paso 7 (o el 6), si se corrió. Si no, el agente arranca solo con el reclamo."""
    for n in (7, 6, 5):
        archivo = RAIZ / "salida" / f"paso_{n:02d}.json"
        if archivo.exists():
            informe = json.loads(archivo.read_text(encoding="utf-8"))["informe"]
            return f"Diagnóstico del paso {n}:\n{informe['diagnostico']}\n\nFix sugerido:\n{informe['fix']}"
    return "Todavía no hay diagnóstico: investigá vos el código."


def copia_del_repo() -> pathlib.Path:
    destino = pathlib.Path(tempfile.mkdtemp(prefix="api-autorizaciones-")) / "api"
    shutil.copytree(caso.API, destino, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    return destino


def pytest(carpeta: pathlib.Path, *args: str) -> tuple[bool, str]:
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args], cwd=carpeta,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    return r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()[-1]


def nombre_del_test(test: str) -> str:
    return next((linea.split("def ", 1)[1].split("(")[0] for linea in test.splitlines()
                 if linea.strip().startswith("def test")), "")


def reemplazar(original: str, actual: str, nuevo: str) -> tuple[str, int]:
    """Reemplaza el bloque `actual` por `nuevo` comparando línea por línea sin la sangría (el modelo suele copiarla
    mal). Las líneas nuevas toman la sangría del archivo. Devuelve el texto y cuántas veces apareció el bloque."""
    lineas = original.splitlines(keepends=True)
    buscadas = [x.strip() for x in actual.strip("\n").splitlines()]
    nuevas = [x.strip() for x in nuevo.strip("\n").splitlines()]
    n = len(buscadas)
    lugares = [i for i in range(len(lineas) - n + 1) if [x.strip() for x in lineas[i:i + n]] == buscadas]
    if len(lugares) != 1 or not any(buscadas):
        return original, len(lugares)
    i = lugares[0]
    sangrias = [linea[:len(linea) - len(linea.lstrip())] for linea in lineas[i:i + n]]
    reemplazo = [sangrias[min(k, n - 1)] + x + "\n" for k, x in enumerate(nuevas)]
    return "".join(lineas[:i] + reemplazo + lineas[i + n:]), 1


def aplicar_y_probar(c: Cambio) -> list[str]:
    """Aplica el cambio en dos copias y corre los tests. Devuelve los problemas (lista vacía = todo bien)."""
    original = (caso.API / c.archivo).read_text(encoding="utf-8") if (caso.API / c.archivo).is_file() else ""
    arreglado, veces = reemplazar(original, c.texto_actual, c.texto_nuevo)
    if veces != 1:
        return [f"texto_actual tiene que aparecer exactamente una vez en {c.archivo} y aparece {veces} veces. "
                "Copialo tal cual del archivo, sin números de línea"]
    test = nombre_del_test(c.test)
    if not test:
        return ["el test tiene que ser una función de pytest cuyo nombre empiece con test_"]

    sin_arreglo, con_arreglo = copia_del_repo(), copia_del_repo()
    for copia in (sin_arreglo, con_arreglo):
        with (copia / "tests" / "test_autorizaciones.py").open("a", encoding="utf-8") as f:
            f.write("\n\n" + c.test.strip() + "\n")
    (con_arreglo / c.archivo).write_text(arreglado, encoding="utf-8")

    problemas = []
    paso, salida = pytest(sin_arreglo, "-k", test)
    print(f"  Test nuevo SIN el arreglo: {'pasa' if paso else 'falla'}  {GRIS}({salida}){FIN}")
    if paso:
        problemas.append(f"el test {test} pasa sin el arreglo: no replica el error")
    paso, salida = pytest(con_arreglo)
    print(f"  Todos los tests CON el arreglo: {'pasan' if paso else 'fallan'}  {GRIS}({salida}){FIN}")
    if not paso:
        problemas.append(f"con el arreglo fallan tests: {salida}")
    if not problemas:  # NUEVO: el código, no el agente, deja el resultado para que lo revise una persona
        diff = difflib.unified_diff(original.splitlines(keepends=True),
                                    (con_arreglo / c.archivo).read_text(encoding="utf-8").splitlines(keepends=True),
                                    f"a/{c.archivo}", f"b/{c.archivo}")
        destino = RAIZ / "salida" / "arreglo.diff"
        destino.parent.mkdir(exist_ok=True)
        destino.write_text("".join(diff) + "\n# test nuevo\n" + c.test.strip() + "\n", encoding="utf-8")
        print(f"  Arreglo guardado en {destino.relative_to(RAIZ)} para el merge request.")
    shutil.rmtree(sin_arreglo.parent, ignore_errors=True)
    shutil.rmtree(con_arreglo.parent, ignore_errors=True)
    return problemas


print(f"{NEGRITA}Paso 8: humano en el medio{FIN}\nReclamo RC-2041 · el agente propone el arreglo, vos decidís\n")
desarrollador = Agent(
    name="desarrollador", model=modelo(cache=True, temperatura=0), callback_handler=None,
    tools=[mcp_repo.cliente(["leer_archivo", "buscar_en_repo", "probar_venta"])],  # solo lectura y pruebas
    hooks=[mostrar_actividad("desarrollador")],
    system_prompt=prompts.ROL + "\nAhora sos el desarrollador que arregla el error. Leé el código antes de proponer: "
                  "texto_actual tiene que ser copia exacta del archivo. Proponé el cambio más chico posible.",
)
pedido = f"Reclamo:\n{caso.reclamo()}\n\n{diagnostico_previo()}\n\nProponé el arreglo y un test que lo demuestre."

while True:
    resultado = desarrollador(pedido, structured_output_model=Cambio)
    cambio: Cambio = resultado.structured_output
    print(f"\n{NEGRITA}Propuesta{FIN}  {GRIS}{resumen(resultado)}{FIN}\n{cambio.explicacion}\n")
    antes = "\n".join("- " + x.strip() for x in cambio.texto_actual.strip("\n").splitlines())
    despues = "\n".join("+ " + x.strip() for x in cambio.texto_nuevo.strip("\n").splitlines())
    print(f"{cambio.archivo}\n{antes}\n{despues}\n\n{cambio.test.strip()}")

    opcion = input("\n[a]probar, [c]orregir, [o]mitir: ").strip(" \ufeff").lower()
    if opcion.startswith("a"):
        print()
        problemas = aplicar_y_probar(cambio)
        if not problemas:
            print(f"\n{NEGRITA}Listo:{FIN} el test replica el error y el arreglo lo resuelve sin romper nada.")
            break
        print("\n  Problemas: " + "; ".join(problemas))
        if input("  ¿Se los paso al agente para que corrija? [s/n]: ").strip().lower().startswith("s"):
            pedido = "Probé tu propuesta y encontré esto, corregila: " + "; ".join(problemas)
            continue
        break
    if opcion.startswith("c"):
        # La corrección vuelve al MISMO agente: conserva la conversación y ajusta la propuesta.
        pedido = "Corregí la propuesta con esta indicación: " + input("¿Qué cambiarías? ")
        continue
    print("Omitido, no se aplicó nada.")
    break
