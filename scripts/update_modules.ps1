# ============================================================
# update_modules.ps1
# Actualiza los módulos custom de Odoo en Docker
# Uso: .\scripts\update_modules.ps1
#      .\scripts\update_modules.ps1 -Modules "optical_clinical"
# ============================================================

param(
    [string]$Modules = "optical_clinical,optical_work_order",
    [string]$Database = "opticas_DB"
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Actualizando modulos Odoo" -ForegroundColor Cyan
Write-Host "  Modulos : $Modules" -ForegroundColor Cyan
Write-Host "  Base de datos: $Database" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Paso 1: Detener el contenedor odoo
Write-Host "`n[1/3] Deteniendo contenedor odoo..." -ForegroundColor Yellow
docker-compose stop odoo

# Paso 2: Ejecutar actualización
Write-Host "`n[2/3] Ejecutando actualizacion de modulos..." -ForegroundColor Yellow
docker-compose run --rm odoo odoo `
    --db_host db `
    --db_port 5432 `
    --db_user odoo `
    --db_password odoo `
    -d $Database `
    -u $Modules `
    --stop-after-init

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n[ERROR] La actualizacion fallo. Revisa los logs." -ForegroundColor Red
    exit 1
}

# Paso 3: Levantar todo
Write-Host "`n[3/3] Levantando servicios..." -ForegroundColor Yellow
docker-compose up -d

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "  Actualizacion completada!" -ForegroundColor Green
Write-Host "  Accede en: http://localhost:8069" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
