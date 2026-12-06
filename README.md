# Taller: agentes con Strands y Bedrock

Paso a paso para construir un agente, desde una pregunta suelta hasta un agente con herramientas, aprobación humana, varios agentes, harness, una API y un servidor listo para AgentCore. El caso de uso es un analista de operaciones de un adquirente que investiga 600 transacciones ficticias de sus comercios: rechazos, terminales y liquidaciones.

Todo corre en tu máquina o en un Codespace. Lo único que se usa de la nube es el modelo (Claude Haiku 4.5 en Amazon Bedrock). Correr los 11 pasos cuesta menos de US$ 0,30.

## Qué hace falta

- Una credencial de Bedrock: la API key que reparte quien da el taller, o un perfil de AWS propio con acceso a Bedrock.
- Una de estas dos opciones:
  - **Opción A, sin instalar nada:** una cuenta de GitHub y un navegador. Ver [En GitHub Codespaces](#opción-a-en-github-codespaces).
  - **Opción B, en tu máquina:** Python 3.11 o superior y Git. Ninguno de los dos necesita permisos de administrador. Ver [En tu máquina](#opción-b-en-tu-máquina).

Las librerías que se instalan con `requirements.txt`:

| Librería | Para qué |
|---|---|
| `strands-agents` | el SDK para armar agentes (pasos 1 a 10) |
| `strands-harness` | el agente con piezas listas (paso 8) |
| `bedrock-agentcore` | el servidor con el formato de AgentCore (paso 10) |
| `boto3` | el cliente de AWS que usa Strands para llamar a Bedrock |
| `pydantic` | la salida estructurada (pasos 3 y 6) |
| `fastapi`, `uvicorn` | la API web (paso 9) |

## Opción A: en GitHub Codespaces

Un Codespace es un VS Code en el navegador con todo ya instalado. Corre en la cuenta de GitHub de cada participante: las cuentas personales tienen horas gratis por mes, de sobra para el taller.

1. Abrí https://github.com/tomasdemarco/taller-agentes-strands.
2. **Code** → **Codespaces** → **Create codespace on main**.
3. Esperá a que termine de instalar (un par de minutos la primera vez).
4. En la terminal del Codespace:

```bash
export AWS_BEARER_TOKEN_BEDROCK="<la key que te pasaron>"
python pasos/00_entorno/verificar.py
```

Los pasos 9 y 10 levantan un servidor: VS Code ofrece abrir el puerto (8000 u 8080) en el navegador.

Al terminar, borrá el Codespace desde https://github.com/codespaces para no gastar horas.

## Opción B: en tu máquina

Si no tenés Python, instalalo sin permisos de administrador desde https://www.python.org/downloads/ con **"Install for current user only"** (en Windows también sirve `winget install Python.Python.3.12 --scope user`). Git tiene una versión portable que tampoco los necesita: https://git-scm.com/download/win.

```powershell
git clone https://github.com/tomasdemarco/taller-agentes-strands
cd taller-agentes-strands
python -m venv .venv
.venv\Scripts\Activate.ps1          # en Linux o Mac: source .venv/bin/activate
pip install -r requirements.txt
```

Si PowerShell no deja activar el venv por la política de ejecución, corré antes `Set-ExecutionPolicy -Scope Process Bypass`. Solo afecta a esa terminal y no pide permisos de administrador.

Configurá la credencial en la misma terminal:

```powershell
# Opción 1: API key del taller (vence al terminar el día)
$env:AWS_BEARER_TOKEN_BEDROCK = "<la key que te pasaron>"

# Opción 2: tu perfil de AWS
$env:AWS_PROFILE = "<tu-perfil>"
```

En Linux o Mac: `export AWS_BEARER_TOKEN_BEDROCK=...`.

Verificá:

```powershell
python pasos/00_entorno/verificar.py
```

Todos los comandos se corren desde la raíz del repo.

## Pasos

| Paso | Tema | Qué se aprende |
|---|---|---|
| [0](pasos/00_entorno) | Entorno | credenciales y primera llamada a Bedrock |
| [1](pasos/01_primer_agente) | Primer agente | `Agent`, prompt de sistema, costo de una llamada |
| [2](pasos/02_herramienta) | Una herramienta | `@tool`, el ciclo del agente, la docstring como manual |
| [3](pasos/03_salida_estructurada) | Salida estructurada | respuestas como objetos pydantic validados |
| [4](pasos/04_varias_herramientas) | Varias herramientas | el agente arma su plan; cuándo inventa números |
| [5](pasos/05_costo_y_contexto) | Costo y contexto | caché de prompt, límites, resumen de conversación |
| [6](pasos/06_humano_en_el_medio) | Humano en el medio | el agente propone, una persona aprueba, el código escribe |
| [7](pasos/07_dos_agentes) | Dos agentes | analista y revisor, en cadena o como herramienta |
| [8](pasos/08_harness) | Harness | subagentes y gestión de contexto con `create_harness` |
| [9](pasos/09_api) | API | FastAPI con streaming y una página web |
| [10](pasos/10_agentcore) | AgentCore | el mismo agente con el formato de AgentCore Runtime, corriendo local |

Cada paso tiene un README con qué mirar y un ejercicio con la solución plegada.

## Estructura

```
comun/          modelo de Bedrock, acceso a datos y herramientas compartidas
datos/          transacciones ficticias (generar.py las recrea igual, semilla 42)
pasos/          un directorio por paso
slides/         presentación del taller (abrir slides/index.html)
infra/          acceso temporal a Bedrock para quien da el taller
.devcontainer/  configuración del Codespace
```

## Otros modelos

Por defecto se usa `us.anthropic.claude-haiku-4-5-20251001-v1:0`. Con un perfil propio podés probar otro:

```powershell
$env:MODELO = "us.anthropic.claude-sonnet-4-6"
```

Los costos que muestran los ejemplos están calculados con precios de Haiku; con otro modelo son solo una referencia.

## Datos

Las transacciones son ficticias, generadas por [`datos/generar.py`](datos/generar.py). Tienen un patrón escondido para que los agentes lo encuentren. No hay datos reales de personas, tarjetas ni comercios.
