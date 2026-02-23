#!/bin/bash
# Guia Rápido - Pipeline Streaming com Lambda + S3

echo "==========================================
Pipeline Streaming - Guia Rápido
==========================================="

echo "
📋 PASSO 1: Instalar dependências
"
pip install -r requirements.txt

echo "
🏗️  PASSO 2: Deploy da infraestrutura
"
cd infrastructure

# Escolher entre Linux/Mac ou Windows
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    powershell -ExecutionPolicy Bypass -File deploy.ps1
else
    chmod +x deploy.sh
    ./deploy.sh
fi

echo "
❗ PASSO 3: Atualizar SNS Topic ARN
"
echo "
1. Copie o SNS Topic ARN do output anterior
2. Edite: sensor_simulator/sensor_simulator.py
3. Atualize: SNS_TOPIC_ARN = 'seu-arn-aqui'
"

echo "
▶️  PASSO 4: Executar simulador
"
echo "
Opção A - Simulação em tempo real (AWS):
  python sensor_simulator/sensor_simulator.py

Opção B - Testes locais (sem AWS):
  python sensor_simulator/local_simulator.py
"

echo "
📊 PASSO 5: Consultar dados no Athena
"
echo "
1. Abra: https://console.aws.amazon.com/athena
2. Database: sensor_data_db
3. Workgroup: sensor-pipeline-workgroup
4. Execute queries de: athena_queries/queries.sql
"

echo "
🛠️  FERRAMENTAS ÚTEIS
"
echo "
Monitor do pipeline:
  python pipeline_manager.py

Verificar logs Lambda:
  aws logs tail /aws/lambda/sensor-data-processor --follow

Listar arquivos S3:
  aws s3 ls s3://sensor-data-pipeline-bucket-<ACCOUNT_ID>/sensor_data/ --recursive
"
