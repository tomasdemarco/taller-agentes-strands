<#
Crea el acceso del taller: despliega infra/workshop-bedrock.yml y genera una API key de Bedrock que vence sola.
Requiere el venv del taller activo (usa boto3 para la key).

Uso:
  ./infra/crear-acceso.ps1 -Email yo@ejemplo.com -Perfil sandbox -Dias 1

La key se muestra una sola vez. Repartila por un canal privado, nunca en el repo.
#>
param(
    [Parameter(Mandatory)] [string] $Email,
    [string] $Perfil = "default",
    [string] $Region = "us-east-1",
    [ValidateRange(1, 7)] [int] $Dias = 1,
    [int] $PresupuestoUsd = 20
)
$ErrorActionPreference = "Stop"
$stack = "workshop-bedrock"
$usuario = "workshop-bedrock-$Region"
$vence = (Get-Date).ToUniversalTime().AddDays($Dias).ToString("yyyy-MM-ddTHH:mm:ssZ")

aws cloudformation deploy --stack-name $stack --template-file (Join-Path $PSScriptRoot "workshop-bedrock.yml") `
    --capabilities CAPABILITY_NAMED_IAM --profile $Perfil --region $Region `
    --parameter-overrides "Vencimiento=$vence" "EmailAlerta=$Email" "PresupuestoUsd=$PresupuestoUsd"
if ($LASTEXITCODE) { throw "falló el despliegue" }

Write-Host "`nUsuario $usuario listo. La política vence $vence (UTC)."
python (Join-Path $PSScriptRoot "api_key.py") crear --usuario $usuario --dias $Dias --perfil $Perfil
if ($LASTEXITCODE) { throw "no se pudo crear la API key" }
