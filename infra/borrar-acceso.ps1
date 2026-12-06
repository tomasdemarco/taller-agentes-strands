<#
Corta el acceso del taller: borra las API keys del usuario y después el stack (usuario, política y alerta).
Requiere el venv del taller activo.

Uso:
  ./infra/borrar-acceso.ps1 -Perfil sandbox
#>
param(
    [string] $Perfil = "default",
    [string] $Region = "us-east-1"
)
$ErrorActionPreference = "Stop"
$stack = "workshop-bedrock"

# CloudFormation no puede borrar un usuario IAM que todavía tiene keys.
python (Join-Path $PSScriptRoot "api_key.py") borrar --usuario "workshop-bedrock-$Region" --perfil $Perfil
if ($LASTEXITCODE) { throw "no se pudieron borrar las keys" }

aws cloudformation delete-stack --stack-name $stack --profile $Perfil --region $Region
aws cloudformation wait stack-delete-complete --stack-name $stack --profile $Perfil --region $Region
Write-Host "Acceso del taller eliminado."
