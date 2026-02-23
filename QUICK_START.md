# 🚀 QUICK START GUIDE

Guia rápido para começar a trabalhar com o pipeline em 15 minutos.

## ⚡ Setup Inicial (5 min)

### 1. Clone & Install
```bash
# Navegar para o diretório
cd pipeline_streaming_com_lambda_s3

# Copiar template de variáveis
cp .env.example .env

# Instalar dependências
make install
```

### 2. Verificar Instalação
```bash
# Verificar Python
python --version  # Python 3.9+

# Verificar Docker
docker --version
docker-compose --version

# Verificar que as dependências foram instaladas
make lint
```

---

## 🎯 Opções de Execução

### Opção A: Development Local (com LocalStack) - ⭐ RECOMENDADO
```bash
# Inicia LocalStack (emula AWS localmente)
make docker-compose-up

# Em outro terminal, rodar sensor simulator
python sensor_simulator/sensor_simulator.py

# Em outro terminal, rodar API (opcional)
python api/app.py

# Verificar dados em S3
docker exec localstack_localstack_1 aws --endpoint-url=http://localhost:4566 s3 ls s3://sensor-data-bucket/
```

**Vantagens:**
- ✅ Sem custos AWS
- ✅ Rápido setup
- ✅ Ambiente isolado
- ✅ Perfeito para testes

**Desvantagens:**
- ❌ Emulação (nem sempre 100% igual AWS)
- ❌ Performance local limitada

---

### Opção B: AWS Real (Development) - Para Staging
```bash
# Configurar credenciais
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=us-east-1

# Deploy infraestrutura
make deploy-infra

# Aguardar criação de recursos (5-10 min)
# Verificar status
aws cloudformation describe-stacks --stack-name sensor-pipeline-stack

# Rodar sensor simulator (contre AWS real)
python sensor_simulator/sensor_simulator.py

# Verificar dados
aws s3 ls s3://sensor-data-bucket-xxxxx/
```

**Vantagens:**
- ✅ Ambiente real (100% idêntico produção)
- ✅ Testes realistas
- ✅ Performance real

**Desvantagens:**
- ❌ Custos AWS
- ❌ Setup mais lento
- ❌ Precisa de credenciais

---

### Opção C: GitHub Actions (CI/CD Automático)
```bash
# Push para GitHub
git add .
git commit -m "Deploy pipeline"
git push origin main

# CI/CD dispara automaticamente:
# 1. Testes (múltiplas versões Python)
# 2. Linting (black, pylint, mypy)
# 3. Build Lambda package
# 4. Deploy CloudFormation
# 5. Smoke tests
# 6. Notificação resultado
```

**Vantagens:**
- ✅ Deploy automático
- ✅ Testes obrigatórios
- ✅ Audit trail (GitHub History)

**Desvantagens:**
- ❌ Precisa de repositório GitHub
- ❌ Precisa de GitHub Secrets (AWS credentials)

---

## 🧪 Rodar Testes

```bash
# Todos os testes
make test

# Apenas unitários
make test-unit

# Apenas integração
make test-integration

# Com relatório de cobertura
make test-coverage

# Teste de carga (Locust)
make load-test
```

**Output esperado:**
```
test_sensor_processor.py::TestSensorValidation::test_valid_sensor PASSED
test_sensor_processor.py::TestSensorValidation::test_invalid_temperature PASSED
test_schemas.py::TestSensorDataInputSchema::test_valid_input PASSED
...
===================== 35 passed in 2.45s =====================
Coverage: 85%
```

---

## 📊 Interagir com Pipeline

### Via Sensor Simulator
```bash
# Gera dados contínuos
python sensor_simulator/sensor_simulator.py

# Output:
# 2026-02-22 14:30:00 - Enviado: SENSOR_001 (Temp: 22.5°C)
# 2026-02-22 14:30:01 - Enviado: SENSOR_002 (Temp: 23.1°C)
# ...
```

### Via API REST
```bash
# Verificar health
curl http://localhost:8000/health

# Enviar sensor individual
curl -X POST http://localhost:8000/api/v1/sensor \
  -H "Content-Type: application/json" \
  -d '{
    "sensor_id": "SENSOR_TEST",
    "timestamp": "2026-02-22T14:30:00Z",
    "temperature": 22.5,
    "humidity": 65.3,
    "pressure": 1013.2,
    "location": "LAB",
    "status": "NORMAL",
    "battery_level": 95.0,
    "signal_strength": -50
  }'

# Resposta
# {
#   "success": true,
#   "message": "Sensor data received",
#   "sensor_id": "SENSOR_TEST",
#   "message_id": "xxxxxxx"
# }

# Enviar lote
curl -X POST http://localhost:8000/api/v1/sensors/batch \
  -H "Content-Type: application/json" \
  -d @batch.json
```

Ver [API_GUIDE.md](API_GUIDE.md) para documentação completa.

### Via AWS CLI
```bash
# Listar tópicos SNS
aws sns list-topics

# Verificar bucket S3
aws s3 ls s3://sensor-data-bucket/

# Ver estrutura de partições
aws s3 ls s3://sensor-data-bucket/ --recursive | head -20

# Exemplo de dados em S3:
# 2026-02-22 sensor-data-bucket/2026/02/22/14/sensor_001_xxx.json
# 2026-02-22 sensor-data-bucket/2026/02/22/14/sensor_002_xxx.json

# Consultar Athena
aws athena start-query-execution \
  --query-string "SELECT * FROM sensor_data LIMIT 10" \
  --query-execution-context Database=sensor_db \
  --result-configuration OutputLocation=s3://sensor-data-bucket/athena-results/
```

---

## 📈 Visualizar Dados

### S3 (Data Lake)
```bash
# Via AWS Console
https://console.aws.amazon.com/s3/

# Via CLI
aws s3 ls s3://sensor-data-bucket/ --recursive

# Estrutura esperada:
# 2026/
#   02/
#     22/
#       14/
#         sensor_001_timestamp.json
#         sensor_002_timestamp.json
```

### Athena (SQL Queries)
```bash
# Via AWS Console
https://console.aws.amazon.com/athena/

# Exemplo de query:
SELECT 
  sensor_id,
  temperature,
  humidity,
  pressure,
  timestamp
FROM sensor_data
WHERE year = 2026 AND month = 2 AND day = 22
ORDER BY timestamp DESC
LIMIT 100;
```

### CloudWatch Logs
```bash
# Ver logs Lambda
make tail-lambda

# Ou manualmente
aws logs tail /aws/lambda/sensor-data-processor --follow

# Ver logs estruturados
aws logs tail /aws/lambda/sensor-data-processor \
  --filter-pattern '{$.level = "ERROR"}'

# Local (docker-compose)
docker logs sensor-pipeline-api
```

### CloudWatch Metrics
```bash
# Via AWS Console
https://console.aws.amazon.com/cloudwatch/

# Métricas esperadas:
# - Lambda: Duration, Errors, Throttles
# - SNS: NumberOfMessagesPublished, NumberOfNotificationsFailed
# - S3: NumberOfObjects, BucketSizeBytes
# - Custom: SensorCount, ProcessingDuration
```

---

## 🔧 Troubleshooting Rápido

### Problema: "Testes falhando"
```bash
# Verificar se todas as dependências estão instaladas
pip list | grep pytest

# Reinstalar dependências
make clean
make install

# Rodar apenas um teste para debug
pytest tests/unit/test_schemas.py -vvv

# Ver output completo
pytest tests/ -s  # -s mostra print statements
```

### Problema: "LocalStack não conecta"
```bash
# Verificar se container está rodando
docker ps | grep localstack

# Reiniciar
make docker-compose-down
make docker-compose-up

# Ver logs
docker logs localstack_localstack_1
```

### Problema: "Credenciais AWS inválidas"
```bash
# Verificar variáveis
echo $AWS_ACCESS_KEY_ID
echo $AWS_SECRET_ACCESS_KEY

# Setar manualmente (temporário)
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=us-east-1

# Ou copiar em .env e carregar
source .env
```

### Problema: "Porta já em uso"
```bash
# Ver processos na porta 8000
lsof -i :8000

# Ou matar processo
kill -9 <PID>

# Trocar port em docker-compose
# Editar docker-compose.yml: ports: "8001:8000"
```

---

## 📚 Arquivos Importantes

| Arquivo | Propósito | Quando Consultar |
|---------|-----------|-----------------|
| [README.md](README.md) | Overview do projeto | Primeira leitura |
| [PROJECT_COMPLETION.md](PROJECT_COMPLETION.md) | Status completo | Entender tudo implementado |
| [API_GUIDE.md](API_GUIDE.md) | Documentação API REST | Integrar dados via HTTP |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Procedures deploy | Fazer deploy em prod |
| [utils/schemas.py](utils/schemas.py) | Modelos Pydantic | Validação de dados |
| [Makefile](Makefile) | Comandos automação | `make help` para listar |
| [requirements.txt](requirements.txt) | Dependências | Instalar packages |

---

## ✅ Checklist: Primeiro Deploy

- [ ] Instalou dependências (`make install`)
- [ ] Rodou testes com sucesso (`make test`)
- [ ] Verificou linting (`make lint`)
- [ ] Iniciou docker-compose (`make docker-compose-up`)
- [ ] Rodou sensor simulator (`python sensor_simulator/sensor_simulator.py`)
- [ ] Enviou dados via API (`curl ... POST /api/v1/sensor`)
- [ ] Verificou dados em S3 (`aws s3 ls`)
- [ ] Rodou query Athena
- [ ] Verificou logs CloudWatch

---

## 💡 Dicas Úteis

### Development Rápido
```bash
# Terminal 1: LocalStack
make docker-compose-up

# Terminal 2: Rodar código e auto-reload
pip install watchgod
watchgod python sensor_simulator/sensor_simulator.py

# Terminal 3: Ver logs
make tail-lambda

# Terminal 4: Testes contínuos
watchgod pytest tests/
```

### Debugging
```python
# Adicionar prints para debug
from utils.logger import logger

logger.debug("Debug info", var=value)
logger.info("Important event", sensor_id=sensor.sensor_id)

# Rodar com debug
pytest tests/ -vvv --tb=long
```

### Performance
```bash
# Medir tempo de execução
time python sensor_simulator/sensor_simulator.py

# Profiling
pip install py-spy
py-spy record -o profile.svg -- python sensor_simulator/sensor_simulator.py

# Ver métricas
make monitor
```

---

## 🆘 Quando Chamar Suporte

Consultar com informações:
1. **Erro exato:** Copiar mensagem completa
2. **Contexto:** Comando que executou
3. **Logs:** Output de `docker logs` ou `aws logs tail`
4. **Ambiente:** `python --version`, `aws --version`
5. **Arquivo afetado:** Path e linhas relevantes

---

## 📞 Referências Rápidas

```bash
# Listar todos os commands Makefile
make help

# Instalar novo package
pip install numpy  # Editar requirements.txt depois!

# Rodar venv em novo terminal
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Ver requirements instalados
pip freeze > requirements-current.txt

# Comparar
diff requirements.txt requirements-current.txt
```

---

**Pronto! Agora você tem um pipeline production-ready. Comece pelo LocalStack para experimentar, depois deploy em AWS.** 🎉

`make help` para ver todos os comandos disponíveis.
