# Script para ativar Virtual Environment no PowerShell
# Uso: .\activate.ps1

Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force
& '.\venv\Scripts\Activate.ps1'

Write-Host ""
Write-Host "✅ Ambiente virtual ativado!" -ForegroundColor Green
Write-Host ""
Write-Host "Comandos úteis:" -ForegroundColor Cyan
Write-Host "  - python --version     (verificar versão)"
Write-Host "  - pip list             (listar pacotes)"
Write-Host "  - make docker-compose-up (subir stack)"
Write-Host "  - pytest               (rodar testes)"
Write-Host ""
Write-Host "Para desativar: deactivate" -ForegroundColor Yellow
