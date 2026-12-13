<#
Crea el acceso del taller: despliega infra/workshop-bedrock.yml y genera una API key de Bedrock que vence sola.
Usa boto3 para la key: toma el Python de -Python, el del .venv del repo o el que esté activo.

Uso:
  ./infra/crear-acceso.ps1 -Email yo@ejemplo.com -Perfil sandbox -Dias 1
  ./infra/crear-acceso.ps1 -Email yo@ejemplo.com -Python C:\ruta\al\venv\Scripts\python.exe

La key se muestra una sola vez. Repartila por un canal privado, nunca en el repo.
#>
param(
    [Parameter(Mandatory)] [string] $Email,
    [string] $Perfil = "default",
    [string] $Region = "us-east-1",
    [ValidateRange(1, 7)] [int] $Dias = 1,
    [int] $PresupuestoUsd = 20,
    [string] $Python = ""
)
$ErrorActionPreference = "Stop"
$stack = "workshop-bedrock"
$usuario = "workshop-bedrock-$Region"
$vence = (Get-Date).ToUniversalTime().AddDays($Dias).ToString("yyyy-MM-ddTHH:mm:ssZ")

# Python con boto3 para crear la key (el AWS CLI todavía no acepta el vencimiento): el que se pase con -Python,
# el del venv del repo o el que esté activo.
function Resolver-Python([string] $Elegido) {
    # En PowerShell 5, con ErrorActionPreference=Stop, lo que un programa escribe en stderr corta el script.
    $ErrorActionPreference = "Continue"
    $venv = Join-Path (Split-Path $PSScriptRoot -Parent) ".venv\Scripts\python.exe"
    $candidatos = @($Elegido, $venv, "python", "py") | Where-Object { $_ }
    foreach ($c in $candidatos) {
        if (-not (Get-Command $c -ErrorAction SilentlyContinue)) { continue }
        $null = & $c -c "import boto3" 2>&1
        if ($LASTEXITCODE -eq 0) { return $c }
    }
    throw "No encontré un Python con boto3. Activá el venv del taller (pip install -r requirements.txt) o pasá -Python <ruta a python.exe>."
}
$py = Resolver-Python $Python   # antes de desplegar: si falta boto3, no deja nada a medias

aws cloudformation deploy --stack-name $stack --template-file (Join-Path $PSScriptRoot "workshop-bedrock.yml") `
    --capabilities CAPABILITY_NAMED_IAM --profile $Perfil --region $Region `
    --parameter-overrides "Vencimiento=$vence" "EmailAlerta=$Email" "PresupuestoUsd=$PresupuestoUsd"
if ($LASTEXITCODE) { throw "falló el despliegue" }

Write-Host "`nUsuario $usuario listo. La política vence $vence (UTC)."
& $py (Join-Path $PSScriptRoot "api_key.py") crear --usuario $usuario --dias $Dias --perfil $Perfil
if ($LASTEXITCODE) { throw "no se pudo crear la API key" }