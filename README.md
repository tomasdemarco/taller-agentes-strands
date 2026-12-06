# Taller: agentes con Strands y Bedrock

Paso a paso para construir un agente, desde una pregunta suelta hasta un agente con herramientas, aprobación humana, varios agentes, harness y una API. El caso de uso es un analista de operaciones de un adquirente que investiga 600 transacciones ficticias de sus comercios: rechazos, terminales y liquidaciones.

Todo corre en tu máquina. Lo único que se usa de la nube es el modelo (Claude Haiku 4.5 en Amazon Bedrock). Correr los 10 pasos cuesta menos de US$ 0,30.

## Antes de empezar

- Python 3.11 o superior.
- Git.
- Una credencial de Bedrock: la API key que reparte quien da el taller, o un perfil de AWS propio con acceso a Bedrock.

## Preparación

```powershell
git clone https://github.com/tomasdemarco/taller-agentes-strands
cd taller-agentes-strands
python -m venv .venv
.venv\Scripts\Activate.ps1          # en Linux o Mac: source .venv/bin/activate
pip install -r requirements.txt
```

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

Cada paso tiene un README con qué mirar y un ejercicio con la solución plegada.

## Estructura

```
comun/          modelo de Bedrock, acceso a datos y herramientas compartidas
datos/          transacciones ficticias (generar.py las recrea igual, semilla 42)
pasos/          un directorio por paso
slides/         presentación del taller (abrir slides/index.html)
```

## Otros modelos

Por defecto se usa `us.anthropic.claude-haiku-4-5-20251001-v1:0`. Con un perfil propio podés probar otro:

```powershell
$env:MODELO = "us.anthropic.claude-sonnet-4-6"
```

Los costos que muestran los ejemplos están calculados con precios de Haiku; con otro modelo son solo una referencia.

## Datos

Las transacciones son ficticias, generadas por [`datos/generar.py`](datos/generar.py). Tienen un patrón escondido para que los agentes lo encuentren. No hay datos reales de personas, tarjetas ni comercios.
