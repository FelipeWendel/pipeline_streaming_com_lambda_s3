# Script para fazer deploy da infraestrutura CloudFormation (Windows PowerShell)

param(
    [string]$StackName = "sensor-pipeline-stack",
    [string]$Region = "us-east-1",
    [string]$Environment = "production"
)

$TemplateFile = "cloudformation_template.yaml"

Write-Host "=== Deploy Pipeline Sensor (Lambda + S3 + Athena) ===" -ForegroundColor Yellow
Write-Host ""

# Validar template
Write-Host "[1/4] Validando template CloudFormation..." -ForegroundColor Yellow
try {
    aws cloudformation validate-template `
        --template-body file://$TemplateFile `
        --region $Region | Out-Null
    Write-Host "✓ Template válido" -ForegroundColor Green
}
catch {
    Write-Host "✗ Erro na validação do template" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Verificar se stack existe
Write-Host "[2/4] Verificando stack existente..." -ForegroundColor Yellow
$stackExists = aws cloudformation describe-stacks `
    --stack-name $StackName `
    --region $Region `
    --query 'Stacks[0].StackStatus' `
    --output text 2>$null

if ($stackExists -and $stackExists -ne "InvalidParameterException") {
    Write-Host "Stack encontrado. Atualizando..."
    $Operation = "UPDATE"
    aws cloudformation update-stack `
        --stack-name $StackName `
        --template-body file://$TemplateFile `
        --parameters ParameterKey=EnvironmentName, ParameterValue=$Environment `
        --capabilities CAPABILITY_NAMED_IAM `
        --region $Region
}
else {
    Write-Host "Criando novo stack..."
    $Operation = "CREATE"
    aws cloudformation create-stack `
        --stack-name $StackName `
        --template-body file://$TemplateFile `
        --parameters ParameterKey=EnvironmentName, ParameterValue=$Environment `
        --capabilities CAPABILITY_NAMED_IAM `
        --region $Region
}

Write-Host "[3/4] Aguardando conclusão do $Operation..." -ForegroundColor Yellow

$operationComplete = $false
$maxAttempts = 120  # 10 minutos
$attempt = 0

do {
    Start-Sleep -Seconds 5
    $attempt++
    
    $status = aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query 'Stacks[0].StackStatus' `
        --output text 2>$null
    
    if ($status -like "*_COMPLETE" -or $status -like "*_FAILED") {
        $operationComplete = $true
    }
    
    if ($attempt % 12 -eq 0) {
        Write-Host "...aguardando ($attempt segundos)" -ForegroundColor Gray
    }
} while (-not $operationComplete -and $attempt -lt $maxAttempts)

if ($status -like "*_FAILED") {
    Write-Host "✗ Erro no $Operation do stack: $status" -ForegroundColor Red
    exit 1
}
elseif ($operationComplete) {
    Write-Host "✓ Stack $Operation com sucesso" -ForegroundColor Green
}
else {
    Write-Host "✗ Timeout aguardando conclusão" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Obter outputs
Write-Host "[4/4] Obtendo outputs do stack..." -ForegroundColor Yellow
Write-Host ""

aws cloudformation describe-stacks `
    --stack-name $StackName `
    --region $Region `
    --query 'Stacks[0].Outputs[*].[OutputKey,OutputValue]' `
    --output table

Write-Host ""
Write-Host "=== Deploy Concluído com Sucesso ===" -ForegroundColor Green
Write-Host ""
Write-Host "Próximos passos:" -ForegroundColor Yellow
Write-Host "1. Atualize as credenciais AWS no sensor_simulator/sensor_simulator.py"
Write-Host "2. Execute o simulador: python sensor_simulator/sensor_simulator.py"
Write-Host "3. Verifique os dados no S3"
Write-Host "4. Execute as queries no Athena"
