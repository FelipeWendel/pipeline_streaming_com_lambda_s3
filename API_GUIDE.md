# API Guide - Sensor Pipeline REST API

## Visão Geral

API REST para enviar dados de sensores ao pipeline ao invés de usar o simulador. Alternativa flexível para integração com sistemas externos.

## Iniciar API

```bash
# Com docker-compose
make docker-compose-up

# Ou manualmente
export FLASK_ENV=development
export SNS_TOPIC_ARN=arn:aws:sns:us-east-1:000000000000:sensor-events
python api/app.py
```

A API estará disponível em: `http://localhost:8000`

## Endpoints

### 1. Health Check
```http
GET /health
```

**Resposta:**
```json
{
  "status": "healthy",
  "service": "sensor-pipeline-api",
  "version": "1.0"
}
```

### 2. Enviar Sensor Individual
```http
POST /api/v1/sensor
Content-Type: application/json
```

**Body:**
```json
{
  "sensor_id": "SENSOR_001",
  "timestamp": "2026-02-22T14:30:00Z",
  "temperature": 22.5,
  "humidity": 65.3,
  "pressure": 1013.2,
  "location": "FACILITY_1",
  "status": "NORMAL",
  "battery_level": 87.5,
  "signal_strength": -65
}
```

**Resposta (202 Accepted):**
```json
{
  "success": true,
  "message": "Sensor data received",
  "sensor_id": "SENSOR_001",
  "message_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef"
}
```

**Validações:**
- `temperature`: -50 a 50°C
- `humidity`: 0 a 100%
- `pressure`: 900 a 1100 hPa
- `status`: NORMAL, WARNING, CRITICAL, OFFLINE
- `sensor_id`: string obrigatória
- `timestamp`: ISO8601 válido

**Exemplo cURL:**
```bash
curl -X POST http://localhost:8000/api/v1/sensor \
  -H "Content-Type: application/json" \
  -d '{
    "sensor_id": "SENSOR_001",
    "timestamp": "2026-02-22T14:30:00Z",
    "temperature": 22.5,
    "humidity": 65.3,
    "pressure": 1013.2,
    "location": "FACILITY_1",
    "status": "NORMAL",
    "battery_level": 87.5,
    "signal_strength": -65
  }'
```

### 3. Enviar Lote de Sensores
```http
POST /api/v1/sensors/batch
Content-Type: application/json
```

**Body:**
```json
{
  "sensors": [
    {
      "sensor_id": "SENSOR_001",
      "timestamp": "2026-02-22T14:30:00Z",
      "temperature": 22.5,
      "humidity": 65.3,
      "pressure": 1013.2,
      "location": "FACILITY_1",
      "status": "NORMAL",
      "battery_level": 87.5,
      "signal_strength": -65
    },
    {
      "sensor_id": "SENSOR_002",
      "timestamp": "2026-02-22T14:30:01Z",
      "temperature": 23.1,
      "humidity": 62.5,
      "pressure": 1013.5,
      "location": "FACILITY_2",
      "status": "NORMAL",
      "battery_level": 92.0,
      "signal_strength": -58
    }
  ]
}
```

**Resposta (202 Accepted):**
```json
{
  "success": true,
  "total": 2,
  "results": [
    {
      "sensor_id": "SENSOR_001",
      "status": "sent",
      "message_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef"
    },
    {
      "sensor_id": "SENSOR_002",
      "status": "sent",
      "message_id": "b2c3d4e5-f6a7-8901-2345-67890abcdef1"
    }
  ]
}
```

**Exemplo cURL:**
```bash
curl -X POST http://localhost:8000/api/v1/sensors/batch \
  -H "Content-Type: application/json" \
  -d @sensors_batch.json
```

### 4. Status do Pipeline
```http
GET /api/v1/status
```

**Resposta:**
```json
{
  "status": "operational",
  "sns_topic": "arn:aws:sns:us-east-1:000000000000:sensor-events",
  "sns_subscriptions": "0"
}
```

## Códigos de Status HTTP

| Código | Significado | Descrição |
|--------|-------------|-----------|
| 200 | OK | Requisição bem-sucedida (GET) |
| 202 | Accepted | Dados recebidos e enfileirados (POST) |
| 400 | Bad Request | Dados inválidos ou JSON malformado |
| 404 | Not Found | Endpoint não existe |
| 405 | Method Not Allowed | Método HTTP não permitido |
| 500 | Server Error | Erro interno do servidor |

## Tratamento de Erros

### Erro de Validação
```json
{
  "error": "Validation error",
  "details": [
    {
      "loc": ["temperature"],
      "msg": "ensure this value is less than or equal to 50",
      "type": "value_error.number.not_le"
    }
  ]
}
```

### Erro de Servidor
```json
{
  "error": "Internal server error"
}
```

## Exemplos de Uso

### Python com Requests
```python
import requests
import json

# Enviar sensor individual
response = requests.post(
    'http://localhost:8000/api/v1/sensor',
    json={
        "sensor_id": "SENSOR_001",
        "timestamp": "2026-02-22T14:30:00Z",
        "temperature": 22.5,
        "humidity": 65.3,
        "pressure": 1013.2,
        "location": "FACILITY_1",
        "status": "NORMAL",
        "battery_level": 87.5,
        "signal_strength": -65
    }
)

print(response.status_code)
print(response.json())

# Enviar lote
sensors = [
    {"sensor_id": f"SENSOR_{i:03d}", ...}
    for i in range(10)
]

response = requests.post(
    'http://localhost:8000/api/v1/sensors/batch',
    json={"sensors": sensors}
)

print(response.json())
```

### Node.js com Fetch
```javascript
// Enviar sensor
fetch('http://localhost:8000/api/v1/sensor', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    sensor_id: 'SENSOR_001',
    timestamp: new Date().toISOString(),
    temperature: 22.5,
    humidity: 65.3,
    pressure: 1013.2,
    location: 'FACILITY_1',
    status: 'NORMAL',
    battery_level: 87.5,
    signal_strength: -65
  })
})
.then(res => res.json())
.then(data => console.log(data))
.catch(err => console.error(err));
```

### Java com HttpClient
```java
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.URI;

HttpClient client = HttpClient.newHttpClient();

String json = """
{
  "sensor_id": "SENSOR_001",
  "timestamp": "2026-02-22T14:30:00Z",
  "temperature": 22.5,
  "humidity": 65.3,
  "pressure": 1013.2,
  "location": "FACILITY_1",
  "status": "NORMAL",
  "battery_level": 87.5,
  "signal_strength": -65
}
""";

HttpRequest request = HttpRequest.newBuilder()
    .uri(URI.create("http://localhost:8000/api/v1/sensor"))
    .header("Content-Type", "application/json")
    .POST(HttpRequest.BodyPublishers.ofString(json))
    .build();

HttpResponse<String> response = client.send(request, 
    HttpResponse.BodyHandlers.ofString());

System.out.println(response.statusCode());
System.out.println(response.body());
```

## Teste de Carga

```bash
# Com locust
make load-test

# Ou manualmente
locust -f tests/load/test_api_load.py \
  --host=http://localhost:8000 \
  --users=100 \
  --spawn-rate=10 \
  --run-time=60s
```

## Integração com Sistema Externo

Para integrar um sistema externo:

1. **Substituir o simulador:**
   ```bash
   # Em vez de rodar sensor_simulator.py, rodar api/app.py
   make api-start
   ```

2. **Enviar dados periodicamente:**
   ```python
   import requests
   import time
   
   while True:
       requests.post('http://api-endpoint/api/v1/sensor', json={...})
       time.sleep(30)  # A cada 30 segundos
   ```

3. **Monitorar respostas:**
   ```python
   response = requests.post('http://api/api/v1/sensor', json={...})
   if response.status_code == 202:
       print(f"Enviado: {response.json()['message_id']}")
   else:
       print(f"Erro: {response.json()['error']}")
   ```

## Logs

A API emite logs estruturados em JSON. Ver em:
- **Console**: STDOUT (desenvolvimento)
- **CloudWatch**: `aws logs tail /aws/lambda/sensor-data-processor` (produção)

Exemplo de log:
```json
{
  "timestamp": "2026-02-22T14:30:00.000Z",
  "level": "INFO",
  "logger": "api.app",
  "message": "Sensor data received via API",
  "sensor_id": "SENSOR_001",
  "message_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "module": "app",
  "function": "send_sensor_data"
}
```

## Performance

- **Latência**: < 100ms por request (em condições normais)
- **Throughput**: ~1000 requisições/segundo (com adequado dimensionamento)
- **Timeout**: 30 segundos por request (configurável)

## Segurança

Em produção, adicionar:
- **API Key / JWT**: `X-API-Key` header
- **Rate Limiting**: 1000 req/min por chave
- **CORS**: Configurar origins permitidos
- **HTTPS**: Usar certificado SSL/TLS
- **WAF**: AWS Web Application Firewall

Exemplo com API Key:
```python
# No app.py
API_KEY = os.getenv('API_KEY')

@app.before_request
def check_api_key():
    key = request.headers.get('X-API-Key')
    if key != API_KEY:
        return {'error': 'Unauthorized'}, 401
```

## Troubleshooting

### Endpoint não responde
- Verificar se API está rodando: `curl http://localhost:8000/health`
- Verificar logs: `docker logs sensor-pipeline-api`
- Verificar SNS topic: `aws sns list-topics`

### Validação falha
- Verificar schema: [schemas.py](utils/schemas.py)
- Ver detalhes do erro na resposta 400
- Verificar formato de timestamp: ISO8601 (ex: 2026-02-22T14:30:00Z)

### Dados não chegam em S3
- Verificar Lambda logs: `aws logs tail /aws/lambda/sensor-data-processor`
- Verificar SNS subscriptions: `aws sns list-subscriptions --topic-arn <ARN>`
- Verificar S3 bucket: `aws s3 ls s3://sensor-data-bucket/`

## Suporte

Para dúvidas, consultar:
- [README.md](README.md) - Overview do projeto
- [DEPLOYMENT.md](DEPLOYMENT.md) - Guia de deployment
- [utils/schemas.py](utils/schemas.py) - Modelos de dados
