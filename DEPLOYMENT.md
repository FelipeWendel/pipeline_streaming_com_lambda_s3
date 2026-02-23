# 🚀 DEPLOYMENT GUIDE - Pipeline Streaming

## 📋 Índice
1. [Pré-requisitos](#pré-requisitos)
2. [Ambiente de Desenvolvimento](#desenvolvimento)
3. [Staging](#staging)
4. [Produção](#produção)
5. [Monitoramento](#monitoramento)
6. [Rollback](#rollback)
7. [Troubleshooting](#troubleshooting)

---

## 🔧 Pré-requisitos

### Sistemas
- Python 3.9+
- Docker & Docker Compose
- AWS CLI v2
- Git
- Make (Linux/Mac) ou equivalente (Windows)

### AWS
- Conta AWS ativa
- IAM User com permissões para:
  - CloudFormation
  - Lambda
  - S3
  - SNS
  - SQS
  - Athena
  - Glue
  - CloudWatch

### Credenciais
```bash
# Configurar AWS CLI
aws configure
# Insira:
# AWS Access Key ID: [seu_access_key]
# AWS Secret Access Key: [seu_secret_key]
# Default region: us-east-1
# Default output format: json
```

---

## 🛠️ Ambiente de Desenvolvimento

### Setup Inicial
```bash
# 1. Clonar repositório
git clone <repo-url>
cd pipeline_streaming_com_lambda_s3

# 2. Instalar dependências
make install

# 3. Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas credenciais

# 4. Rodar testes
make test

# 5. Iniciar stack local (opcional)
make docker-compose-up

# 6. Rodar simulador testes
make simulate-local
```

### Workflow de Desenvolvimento
```bash
# Começar nova feature
git checkout -b feature/nova-feature

# Desenvolver e testar
make lint      # Lint de código
make test-unit # Testes unitários
make format    # Formatar código

# Commit e push
git add .
git commit -m "feat: descrição da feature"
git push origin feature/nova-feature

# Criar Pull Request
# GitHub Actions rodará testes automaticamente
```

### LocalStack (Desenvolvimento Local)
```bash
# Iniciar LocalStack
make docker-compose-up

# Acessar LocalStack
localhost:4566

# Parar
make docker-compose-down

# Visualizar logs
make docker-compose-logs
```

---

## 📦 Staging

### Deploy em Staging
```bash
# 1. Via GitHub Actions (recomendado)
# - Push para branch 'develop'
# - GitHub Actions deploya automaticamente em staging

# 2. Manual (se necessário)
cd infrastructure
./deploy.ps1 -StackName "sensor-pipeline-stack-staging" \
             -Region "us-east-1" \
             -Environment "staging"
```

### Validación Staging
```bash
# Rodar integration tests
make test-integration

# Executar smoke tests
pytest tests/integration -v -k "not slow"

# Monitorar logs
aws logs tail /aws/lambda/sensor-data-processor --follow

# Testar dados no S3
aws s3 ls s3://sensor-data-pipeline-bucket-staging/sensor_data/ --recursive

# Verificar Athena
aws athena start-query-execution \
  --query-string "SELECT COUNT(*) FROM sensor_data" \
  --query-execution-context Database=sensor_data_db \
  --result-configuration OutputLocation=s3://athena-results/
```

### Critérios de Aprovação Staging
- ✅ Testes unitários passando (>80% cobertura)
- ✅ Testes integração passando
- ✅ Linting sem erros críticos
- ✅ Deploy sem erros
- ✅ Dados aparecem no S3
- ✅ Queries Athena funcionam
- ✅ Alarms CloudWatch disparam corretamente

---

## 🎯 Produção

### Pre-deployment Checklist
```bash
# Verificação de código
[ ] Todos os testes passando
[ ] Code review aprovado
[ ] Documentação atualizada
[ ] CHANGELOG.md atualizado
[ ] Versão incrementada (SemVer)
[ ] Secrets configurados em AWS

# Verificação de infraestrutura
[ ] CloudFormation template validado
[ ] Backup de dados anterior confirmado
[ ] Disaster recovery plan testado
[ ] Capacidade AWS verificada
[ ] Limites de taxa ajustados
[ ] Monitoramento configurado

# Verificação de segurança
[ ] Credenciais não em hardcode
[ ] IAM policies revisados
[ ] KMS encryption ativado (S3, RDS)
[ ] VPC endpoints configurados
[ ] Security groups corretos
[ ] OWASP Top 10 revisado
```

### Deploy em Produção
```bash
# Opção 1: GitHub Actions (RECOMENDADO)
# - Push para 'main' ou manual trigger em GitHub
# - Actions validam, testam e fazem deploy

# Opção 2: Manual via CloudFormation
cd infrastructure

# Validar template
aws cloudformation validate-template \
  --template-body file://cloudformation_template.yaml

# Deploy
aws cloudformation create-stack \
  --stack-name sensor-pipeline-stack-prod \
  --template-body file://cloudformation_template.yaml \
  --parameters \
    ParameterKey=EnvironmentName,ParameterValue=production \
  --capabilities CAPABILITY_NAMED_IAM \
  --region us-east-1

# Ou se stack existe, update
aws cloudformation update-stack \
  --stack-name sensor-pipeline-stack-prod \
  --template-body file://cloudformation_template.yaml \
  --parameters \
    ParameterKey=EnvironmentName,ParameterValue=production \
  --capabilities CAPABILITY_NAMED_IAM \
  --region us-east-1

# Aguardar conclusão
aws cloudformation wait stack-create-complete \
  --stack-name sensor-pipeline-stack-prod \
  --region us-east-1

# Obter outputs
aws cloudformation describe-stacks \
  --stack-name sensor-pipeline-stack-prod \
  --query 'Stacks[0].Outputs'
```

### Post-deployment Verification
```bash
# 1. Verificar função Lambda
aws lambda get-function \
  --function-name sensor-data-processor

# 2. Testar invocação
aws lambda invoke \
  --function-name sensor-data-processor \
  --cli-binary-format raw-in-base64-out \
  --payload '{"Records":[{"Sns":{"Message":"{\"sensor_id\":\"TEST\",\"timestamp\":\"2026-02-22T14:00:00Z\",\"temperature\":22.5,\"humidity\":65,\"pressure\":1013,\"location\":\"TEST\",\"status\":\"NORMAL\"}"}}]}' \
  response.json

cat response.json

# 3. Verificar S3
aws s3 ls s3://sensor-data-pipeline-bucket-prod/ --recursive | head -20

# 4. Verificar SNS
aws sns list-subscriptions-by-topic \
  --topic-arn arn:aws:sns:us-east-1:ACCOUNT:sensor-events

# 5. Verificar DLQ
aws sqs receive-message \
  --queue-url https://sqs.us-east-1.amazonaws.com/ACCOUNT/sensor-events-dlq

# 6. Verificar Athena
aws athena start-query-execution \
  --query-string "SHOW TABLES" \
  --query-execution-context Database=sensor_data_db \
  --result-configuration OutputLocation=s3://athena-results/
```

### Monitoramento Pós-deployment
```bash
# Logs Lambda
aws logs tail /aws/lambda/sensor-data-processor --follow

# Métricas
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=sensor-data-processor \
  --start-time 2026-02-22T00:00:00Z \
  --end-time 2026-02-22T23:59:59Z \
  --period 3600 \
  --statistics Sum,Average

# Alarmes
aws cloudwatch describe-alarms \
  --alarm-names sensor-processor-lambda-errors
```

---

## 📊 Monitoramento

### CloudWatch Dashboard
```bash
# Criar dashboard
aws cloudwatch put-dashboard \
  --dashboard-name SensorPipelineDashboard \
  --dashboard-body file://monitoring/dashboard.json
```

### Alertas
Configurados automaticamente no CloudFormation:
- Lambda errors > 5 em 5min
- SNS publish errors
- S3 request rate limits
- Athena query timeouts

### Access CloudWatch
```
https://console.aws.amazon.com/cloudwatch/home?region=us-east-1#dashboards:
```

---

## 🔄 Rollback

### Rollback Automático (GitHub)
Se deploy falha, GitHub Actions mantém versão anterior.

### Rollback Manual
```bash
# 1. Identificar versão anterior
aws cloudformation list-stacks \
  --query "StackSummaries[?StackName=='sensor-pipeline-stack-prod']" \
  | grep -i update

# 2. Usar template anterior
git log --oneline infrastructure/cloudformation_template.yaml
git checkout HASH infrastructure/cloudformation_template.yaml

# 3. Atualizar lambda para versão anterior
aws lambda publish-version \
  --function-name sensor-data-processor

# 4. Fazer update do stack
aws cloudformation update-stack \
  --stack-name sensor-pipeline-stack-prod \
  --template-body file://infrastructure/cloudformation_template.yaml

# 5. Aguardar conclusão
aws cloudformation wait stack-update-complete \
  --stack-name sensor-pipeline-stack-prod
```

### Data Backup/Restore
```bash
# Backup S3 (versioning está ativado)
aws s3api list-object-versions \
  --bucket sensor-data-pipeline-bucket-prod

# Restore specific version
aws s3api get-object \
  --bucket sensor-data-pipeline-bucket-prod \
  --key sensor_data/year=2026/month=02/day=22/hour=14/data_1530.json.gz \
  --version-id VersionId \
  restored_file.json.gz
```

---

## 🐛 Troubleshooting

### Lambda não processa eventos
```bash
# Verificar logs
aws logs tail /aws/lambda/sensor-data-processor --follow

# Verificar DLQ
aws sqs receive-message \
  --queue-url https://sqs.us-east-1.amazonaws.com/ACCOUNT/sensor-events-dlq \
  --attribute-names All \
  --message-attribute-names All

# Testar invocação
aws lambda invoke --function-name sensor-data-processor response.json
cat response.json
```

### Dados não aparecem no S3
```bash
# Verificar bucket existe
aws s3 ls | grep sensor-data

# Listar objetos
aws s3 ls s3://sensor-data-pipeline-bucket-prod/ --recursive

# Verificar partições estão criadas
aws s3 ls s3://sensor-data-pipeline-bucket-prod/sensor_data/year=2026/

# Verificar IAM permissions
aws iam get-role-policy \
  --role-name sensor-processor-lambda-role \
  --policy-name S3Access
```

### Athena queries lentas
```bash
# Adicionar partições manualmente
aws athena start-query-execution \
  --query-string "MSCK REPAIR TABLE sensor_data" \
  --query-execution-context Database=sensor_data_db \
  --result-configuration OutputLocation=s3://athena-results/

# Verificar tamanho dados
aws s3 ls s3://sensor-data-pipeline-bucket-prod/ --recursive --summarize

# Usar filtros de partição
-- Bom
SELECT * FROM sensor_data 
WHERE year='2026' AND month='02' AND day='22'

-- Ruim (escaneia tudo)
SELECT COUNT(*) FROM sensor_data
```

### CloudFormation stuck
```bash
# Descrever status
aws cloudformation describe-stack-events \
  --stack-name sensor-pipeline-stack-prod

# Se preso, pode deletar (cuidado!)
aws cloudformation delete-stack \
  --stack-name sensor-pipeline-stack-prod

# E recriar
aws cloudformation create-stack \
  --stack-name sensor-pipeline-stack-prod \
  --template-body file://infrastructure/cloudformation_template.yaml \
  --capabilities CAPABILITY_NAMED_IAM
```

### Custo alto
```bash
# Analisar custos
aws ce get-cost-and-usage \
  --time-period Start=2026-02-01,End=2026-02-22 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by Type=DIMENSION,Key=SERVICE

# Reduzir custos:
# 1. Desativar Athena quando não em uso
# 2. Aumentar batch size no simulador
# 3. Usar gzip compression (já implementado)
# 4. Arquivar dados antigos para Glacier
```

---

## 📅 Manutenção Programada

### Semanal
- [ ] Revisar logs de erro
- [ ] Verificar custo AWS
- [ ] Testar disaster recovery

### Mensal
- [ ] Atualizar dependências
- [ ] Revisar segurança
- [ ] Executar testes de carga
- [ ] Revisar métricas Athena

### Trimestral
- [ ] Audit de acesso IAM
- [ ] Teste completo de failover
- [ ] Revisão de compliance
- [ ] Atualização de documentação

---

## 📞 Contato & Suporte

- **Issues**: Abra issue no GitHub
- **Security**: security@example.com
- **On-call**: Escalation policy via PagerDuty

---

**Última Atualização**: 22 de fevereiro de 2026  
**Versão**: 1.0  
**Status**: Production-ready
