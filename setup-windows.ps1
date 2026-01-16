# OMOP-to-CDISC ETL - Setup Script for Windows
# Este script copia el proyecto a tu directorio GitHub local y lo configura

# Configuración
$githubDir = "C:\Users\hafwa\OneDrive\Documents\GitHub"
$projectName = "omop-to-cdisc-etl"
$destinationPath = Join-Path $githubDir $projectName

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "OMOP-to-CDISC ETL - Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar que el directorio GitHub existe
if (-Not (Test-Path $githubDir)) {
    Write-Host "ERROR: El directorio GitHub no existe: $githubDir" -ForegroundColor Red
    Write-Host "Por favor, verifica la ruta y ejecuta el script nuevamente." -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Directorio GitHub encontrado: $githubDir" -ForegroundColor Green
Write-Host ""

# Verificar si el proyecto ya existe
if (Test-Path $destinationPath) {
    Write-Host "⚠ ADVERTENCIA: El proyecto ya existe en: $destinationPath" -ForegroundColor Yellow
    $response = Read-Host "¿Deseas sobrescribir? (S/N)"
    if ($response -ne "S" -and $response -ne "s") {
        Write-Host "Operación cancelada." -ForegroundColor Yellow
        exit 0
    }
    Write-Host "Eliminando directorio existente..." -ForegroundColor Yellow
    Remove-Item -Path $destinationPath -Recurse -Force
}

# Crear directorio del proyecto
Write-Host "Creando directorio del proyecto..." -ForegroundColor Cyan
New-Item -Path $destinationPath -ItemType Directory -Force | Out-Null

# Nota: Necesitas descargar y extraer el archivo omop-to-cdisc-etl.tar.gz
# o copiar manualmente los archivos aquí

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "INSTRUCCIONES PARA COMPLETAR EL SETUP" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Directorio creado en: $destinationPath" -ForegroundColor Green
Write-Host ""
Write-Host "PRÓXIMOS PASOS:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Descarga el archivo 'omop-to-cdisc-etl.tar.gz' desde Claude" -ForegroundColor White
Write-Host "   (Ya está disponible en los archivos adjuntos)" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Extrae el contenido usando 7-Zip o WinRAR:" -ForegroundColor White
Write-Host "   - Click derecho en el archivo" -ForegroundColor Gray
Write-Host "   - Extraer aquí o Extraer archivos..." -ForegroundColor Gray
Write-Host "   - Si es .tar.gz necesitarás extraer dos veces" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Copia TODO el contenido extraído a:" -ForegroundColor White
Write-Host "   $destinationPath" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Abre PowerShell o Git Bash en ese directorio y ejecuta:" -ForegroundColor White
Write-Host "   cd `"$destinationPath`"" -ForegroundColor Gray
Write-Host "   git init" -ForegroundColor Gray
Write-Host "   git add ." -ForegroundColor Gray
Write-Host "   git commit -m `"Initial release v1.0.0`"" -ForegroundColor Gray
Write-Host ""
Write-Host "5. Crea el repositorio en GitHub.com:" -ForegroundColor White
Write-Host "   - Ve a https://github.com/new" -ForegroundColor Gray
Write-Host "   - Nombre: omop-to-cdisc-etl" -ForegroundColor Gray
Write-Host "   - Público" -ForegroundColor Gray
Write-Host "   - NO inicialices con README" -ForegroundColor Gray
Write-Host ""
Write-Host "6. Conecta y sube el código:" -ForegroundColor White
Write-Host "   git remote add origin https://github.com/TU_USUARIO/omop-to-cdisc-etl.git" -ForegroundColor Gray
Write-Host "   git branch -M main" -ForegroundColor Gray
Write-Host "   git push -u origin main" -ForegroundColor Gray
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "¡Listo! El directorio está preparado." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Abrir el directorio en el explorador
Start-Process explorer.exe $destinationPath
