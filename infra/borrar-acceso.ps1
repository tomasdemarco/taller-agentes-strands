<#
Corta el acceso del taller: borra las API keys del usuario y después el stack (usuario, política y alerta).
Usa boto3 para borrar las keys: toma el Python de -Python, el del .venv del repo o el que esté activo.

Uso:
  ./infra/borrar-acceso.ps1 -Perfil sandbox
#>
param(
    [string] $Perfil = "default",
    [string] $Region = "us-east-1",
    [string] $Python = ""
)
$ErrorActionPreference = "Stop"
$stack = "workshop-bedrock"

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
$py = Resolver-Python $Python

# CloudFormation no puede borrar un usuario IAM que todavía tiene keys.
& $py (Join-Path $PSScriptRoot "api_key.py") borrar --usuario "workshop-bedrock-$Region" --perfil $Perfil
if ($LASTEXITCODE) { throw "no se pudieron borrar las keys" }

aws cloudformation delete-stack --stack-name $stack --profile $Perfil --region $Region
aws cloudformation wait stack-delete-complete --stack-name $stack --profile $Perfil --region $Region
Write-Host "Acceso del taller eliminado."