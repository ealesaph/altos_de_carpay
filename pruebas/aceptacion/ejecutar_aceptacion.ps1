param(
    [string]$Destino = (Join-Path ([Environment]::GetFolderPath("Desktop")) "prueba de aceptación")
)

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$Raiz = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Raiz
$Fecha = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$Salida = Join-Path $Raiz "pruebas\resultados\aceptacion_$Fecha"
New-Item -ItemType Directory -Force -Path $Salida | Out-Null
$Registro = Join-Path $Salida "salida_consola.txt"

$enEjecucion = docker ps --format "{{.Names}}" 2>$null
foreach ($c in "carpay_postgres", "carpay_backend", "carpay_frontend") {
    if ($enEjecucion -notcontains $c) {
        Write-Host "El contenedor $c no está en ejecución. Levante el sistema con:  docker compose up -d --build" -ForegroundColor Red
        exit 1
    }
}

Write-Host "Construyendo la imagen de pruebas de aceptación (Playwright + Chromium)..." -ForegroundColor Cyan
docker build -q -t carpay-aceptacion (Join-Path $Raiz "pruebas\aceptacion") 2>&1 | ForEach-Object { "$_" }

$argumentos = @(
    "run", "--rm", "--network", "carpay_network",
    "--env-file", (Join-Path $Raiz "backend\altosDeCarpay\.env"),
    "-e", "DB_HOST=db", "-e", "DB_PORT=5432", "-e", "POSTGRES_HOST=db", "-e", "POSTGRES_PORT=5432",
    "-e", "PRUEBAS_WEB=http://frontend", "-e", "SALIDA=/salida",
    "-v", ((Join-Path $Raiz "backend\altosDeCarpay") + ":/app"),
    "-v", ((Join-Path $Raiz "pruebas") + ":/app/pruebas"),
    "-v", ($Salida + ":/salida"),
    "carpay-aceptacion", "python", "/app/pruebas/aceptacion/prueba_aceptacion.py"
)
& docker @argumentos 2>&1 | ForEach-Object {
    $linea = "$_"
    if ($linea -eq "System.Management.Automation.RemoteException") { $linea = "" }
    $color = if ($linea -match "\[APROBADO\]") { "Green" } elseif ($linea -match "\[FALLIDO") { "Red" } else { "Gray" }
    Write-Host $linea -ForegroundColor $color
    Add-Content -Path $Registro -Value $linea -Encoding UTF8
}
$codigo = $LASTEXITCODE

New-Item -ItemType Directory -Force -Path $Destino | Out-Null
foreach ($sub in "resultados", "evidencia") {
    $carpeta = Join-Path $Destino $sub
    if (Test-Path $carpeta) { Remove-Item (Join-Path $carpeta "*") -Force -Recurse }
    New-Item -ItemType Directory -Force -Path $carpeta | Out-Null
}
Copy-Item (Join-Path $Salida "capturas\*") (Join-Path $Destino "evidencia") -Force
Get-ChildItem $Salida -File | Copy-Item -Destination (Join-Path $Destino "resultados") -Force
Write-Host ""
Write-Host "Resultados copiados a: $Destino" -ForegroundColor Cyan
exit $codigo
