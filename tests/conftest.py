"""
conftest.py - Configurações e fixtures pytest
Compartilhadas entre todos os testes
"""
import pytest
import json
from unittest.mock import MagicMock, patch
from datetime import datetime


@pytest.fixture
def sample_sensor_data():
    """Amostra de dados de sensor válidos"""
    return {
        "sensor_id": "SENSOR_001",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "temperature": 22.5,
        "humidity": 65.3,
        "pressure": 1013.2,
        "location": "FACILITY_1",
        "status": "NORMAL",
        "battery_level": 87.5,
        "signal_strength": -65
    }


@pytest.fixture
def sample_sns_event(sample_sensor_data):
    """Amostra de evento SNS"""
    return {
        "Records": [
            {
                "Sns": {
                    "Subject": "Sensor Data Event",
                    "Message": json.dumps(sample_sensor_data),
                    "TopicArn": "arn:aws:sns:us-east-1:123456789012:sensor-events"
                }
            }
        ]
    }


@pytest.fixture
def mock_s3_client():
    """Mock do cliente S3"""
    with patch('boto3.client') as mock:
        s3_client = MagicMock()
        mock.return_value = s3_client
        yield s3_client


@pytest.fixture
def mock_sns_client():
    """Mock do cliente SNS"""
    with patch('boto3.client') as mock:
        sns_client = MagicMock()
        mock.return_value = sns_client
        yield sns_client


@pytest.fixture
def mock_athena_client():
    """Mock do cliente Athena"""
    with patch('boto3.client') as mock:
        athena_client = MagicMock()
        mock.return_value = athena_client
        yield athena_client


@pytest.fixture
def aws_credentials():
    """Mock de credenciais AWS"""
    with patch.dict('os.environ', {
        'AWS_ACCESS_KEY_ID': 'testing',
        'AWS_SECRET_ACCESS_KEY': 'testing',
        'AWS_SECURITY_TOKEN': 'testing',
        'AWS_SESSION_TOKEN': 'testing',
        'AWS_DEFAULT_REGION': 'us-east-1'
    }):
        yield


@pytest.fixture
def sensor_threshold_config():
    """Configuração de thresholds para testes"""
    return {
        'temperature_high': 28,
        'temperature_low': 10,
        'humidity_high': 80,
        'humidity_low': 20,
        'pressure_high': 1020,
        'pressure_low': 990,
        'battery_low': 30,
        'signal_weak': -90
    }


@pytest.fixture
def invalid_sensor_data():
    """Amostra de dados inválidos"""
    return {
        "sensor_id": "",  # Vazio - inválido
        "timestamp": "2026-02-22",  # Formato inválido
        "temperature": 60,  # Fora do range
        "humidity": 150,  # Acima de 100%
        "pressure": 2000,  # Fora do range
        "location": "",  # Vazio
        "status": "UNKNOWN"  # Status inválido
    }


@pytest.fixture
def critical_alert_sensor():
    """Sensor com alertas críticos"""
    return {
        "sensor_id": "SENSOR_CRITICAL",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "temperature": 35,  # Temperatura alta
        "humidity": 95,  # Umidade alta
        "pressure": 950,  # Pressão baixa
        "location": "FACILITY_2",
        "status": "CRITICAL",
        "battery_level": 5,  # Bateria baixa
        "signal_strength": -120  # Sinal fraco
    }


# Configurações para markers
def pytest_configure(config):
    """Registrar custom markers"""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "load: mark test as a load test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow"
    )
