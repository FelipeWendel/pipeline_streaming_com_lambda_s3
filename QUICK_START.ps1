# Guia Rápido - Pipeline Streaming com Lambda + S3

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Pipeline Streaming - Guia Rápido" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

Write-Host "`n📋 PASSO 1: Instalar dependências" -ForegroundColor Yellow
Write-Host "pip install -r requirements.txt"

Write-Host "`n🏗️  PASSO 2: Deploy da infraestrutura" -ForegroundColor Yellow
Write-Host "cd infrastructure`n.\deploy.ps1"

Write-Host "`n❗ PASSO 3: Atualizar SNS Topic ARN" -ForegroundColor Yellow
Write-Host @"
1. Copie o SNS Topic ARN do output anterior
2. Edite: sensor_simulator/sensor_simulator.py
3. Atualize: SNS_TOPIC_ARN = 'seu-arn-aqui'
"@

Write-Host "`n▶️  PASSO 4: Executar simulador" -ForegroundColor Yellow
Write-Host @"
Opção A - Simulação em tempo real (AWS):
  python sensor_simulator/sensor_simulator.py

Opção B - Testes locais (sem AWS):
  python sensor_simulator/local_simulator.py
"@

Write-Host "`n📊 PASSO 5: Consultar dados no Athena" -ForegroundColor Yellow
Write-Host @"
1. Abra: https://console.aws.amazon.com/athena
2. Database: sensor_data_db
3. Workgroup: sensor-pipeline-workgroup
4. Execute queries de: athena_queries/queries.sql
"@

Write-Host "`n🛠️  FERRAMENTAS ÚTEIS" -ForegroundColor Yellow
Write-Host @"
Monitor do pipeline:
  python pipeline_manager.py

Verificar estrutura do projeto:
  tree /F

Listar arquivos S3:
  aws s3 ls s3://sensor-data-pipeline-bucket-123456789012/sensor_data/ --recursive
"@

Write-Host "`n✅ PRONTO! Comece pelo Passo 1" -ForegroundColor Green
