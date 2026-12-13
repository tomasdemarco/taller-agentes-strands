# Taller: agentes con Strands y Bedrock

Paso a paso para construir un agente que atiende un reclamo real (ficticio) de un comercio, desde una pregunta suelta hasta un sistema con herramientas, varios agentes, MCP, aprobación humana, una API y un servidor listo para AgentCore.

**El caso:** llega el reclamo RC-2041. Electro Hogar dice que desde el martes le rechazan casi todas las ventas en 12 cuotas. Quien lo atiende tiene el log de producción de noviembre, la lista de despliegues y el repo de la API de autorizaciones (código, documento funcional e historial de git). Paso a paso, el agente va a poder ver más cosas y hacer más, y el informe va a mejorar: lo medimos con un juez en cada paso.

Todo corre en tu máquina o en un Codespace. Lo único que se usa de la nube es el modelo (Claude Haiku 4.5 en Amazon Bedrock). Correr los 11 pasos cuesta unos US$ 0,50; con todos los ejercicios, alrededor de US$ 1,20.

## Qué hace falta

- Una credencial de Bedrock: la API key que reparte quien da el taller, o un perfil de AWS propio con acceso a Bedrock.
- Una de estas dos opciones:
  - **Opción A, sin instalar nada:** una cuenta de GitHub y un navegador. Ver [En GitHub Codespaces](#opción-a-en-github-codespaces).
  - **Opción B, en tu máquina:** Python 3.11 o superior y Git. Ninguno de los dos necesita permisos de administrador. Ver [En tu máquina](#opción-b-en-tu-máquina).

Las librerías que se instalan con `requirements.txt`:

| Librería | Para qué |
|---|---|
| `strands-agents` | el SDK para armar agentes (todos los pasos) |
| `mcp` | el servidor MCP del equipo de la API (paso 7) |
| `strands-harness` | el agente con piezas listas (paso 9) |
| `bedrock-agentcore` | el servidor con el formato de AgentCore (paso 11) |
| `boto3` | el cliente de AWS que usa Strands para llamar a Bedrock |
| `pydantic` | la salida estructurada (pasos 5 en adelante) |
| `fastapi`, `uvicorn` | la API web (paso 10) y la API del caso |
| `pytest` | los tests de la API del caso (paso 8) |

## Opción A: en GitHub Codespaces

Un Codespace es un VS Code en el navegador con todo ya instalado. Corre en la cuenta de GitHub de cada participante, en una máquina de 4 núcleos. Las cuentas personales traen 120 horas-núcleo gratis por mes: el taller usa unas 12 (3 horas × 4 núcleos). Lo que te queda lo ves en https://github.com/settings/billing/usage, filtrando por Codespaces.

1. Abrí https://github.com/tomasdemarco/taller-agentes-strands.
2. **Code** → **Codespaces** → **Create codespace on main**.
3. Esperá a que termine de instalar (un par de minutos la primera vez).
4. En la terminal del Codespace:

```bash
export AWS_BEARER_TOKEN_BEDROCK="<la key que te pasaron>"
python pasos/00_entorno/verificar.py
```

Los pasos 10 y 11 levantan un servidor: VS Code ofrece abrir el puerto (8000 u 8080) en el navegador.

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

| Paso | Tema | Qué se aprende | Puntaje en las pruebas |
|---|---|---|---|
| [0](pasos/00_entorno) | Entorno | credenciales y primera llamada a Bedrock | |
| [1](pasos/01_reclamo) | Un agente que lee el reclamo | `Agent`, prompt de sistema, por qué pedirle que no invente | 0/8 |
| [2](pasos/02_buscar_en_el_log) | Busca en el log | `@tool`, el ciclo del agente, la docstring como manual | 0/8 |
| [3](pasos/03_contar_y_despliegues) | Cuenta y ve despliegues | que el código cuente, no el modelo | 2/8 |
| [4](pasos/04_codigo_y_funcional) | Lee el código y el git | herramientas de solo lectura acotadas | 5/8 |
| [5](pasos/05_especialistas_en_paralelo) | Especialistas en paralelo | `GraphBuilder`, salida estructurada | 6/8 |
| [6](pasos/06_cache_y_limites) | Caché y topes | caché de prompt, topes de tiempo y de ejecuciones | 6/8 |
| [7](pasos/07_mcp) | MCP | un servidor MCP de otro equipo; el mismo servidor desde Kiro | 8/8 |
| [8](pasos/08_humano_en_el_medio) | Humano en el medio | el agente propone, una persona aprueba, el código aplica y prueba | |
| [9](pasos/09_harness) | Harness | subagentes con `create_harness`, y cuánto cuestan | 7/8 |
| [10](pasos/10_api) | API | FastAPI con streaming y una página web | |
| [11](pasos/11_agentcore) | AgentCore | el mismo agente con el formato de AgentCore Runtime, corriendo local | |

El puntaje sale de `herramientas/evaluar.py`: un agente "juez" que conoce la verdad del caso revisa 8 puntos del informe (impacto, inicio, causa, regla funcional, pruebas y fix). Cambia un poco entre corridas.

Cada paso tiene un README con qué mirar y un ejercicio, con la solución plegada y lo que pasó al probarlo.

## Estructura

```
caso/                el reclamo, el log de producción y los despliegues (todo ficticio)
api-autorizaciones/  la API del caso: código, tests, documento funcional y changelog
comun/               modelo de Bedrock, acceso al caso, herramientas, informe y salida por terminal
servidores/          el servidor MCP del equipo de la API (paso 7)
pasos/               un directorio por paso
herramientas/        el juez que pone puntaje a cada paso (para quien da el taller)
slides/              presentación del taller (abrir slides/index.html)
infra/               acceso temporal a Bedrock para quien da el taller
.devcontainer/       configuración del Codespace
```

## Otros modelos

Por defecto se usa `us.anthropic.claude-haiku-4-5-20251001-v1:0`. Con un perfil propio podés probar otro:

```powershell
$env:MODELO = "us.anthropic.claude-sonnet-4-6"
```

Los costos que muestran los ejemplos están calculados con precios de Haiku; con otro modelo son solo una referencia.

## Datos

Todo es ficticio: el reclamo, el log (`caso/generar_log.py` lo recrea igual) y la API. No hay datos reales de personas, tarjetas ni comercios. Si querés resolver el caso sin spoilers, no mires `caso/generar_log.py` ni `herramientas/evaluar.py`.
