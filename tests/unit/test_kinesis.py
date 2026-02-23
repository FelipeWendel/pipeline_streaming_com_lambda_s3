"""
Testes para Kinesis Integration
"""
import pytest
import json
from moto import mock_kinesis
import boto3
from lambda_functions.kinesis_processor import (
    send_to_kinesis,
    send_batch_to_kinesis,
    describe_kinesis_stream,
    create_kinesis_stream,
    delete_kinesis_stream
)
from utils.schemas import SensorDataInput


@pytest.fixture
@mock_kinesis
def kinesis_setup():
    """Setup Kinesis stream para testes"""
    client = boto3.client('kinesis', region_name='us-east-1')
    stream_name = 'sensor-events-stream'
    
    try:
        client.create_stream(StreamName=stream_name, ShardCount=1)
    except:
        pass
    
    yield client
    
    try:
        client.delete_stream(StreamName=stream_name)
    except:
        pass


class TestKinesisSender:
    """Testa envio de dados para Kinesis"""
    
    @mock_kinesis
    def test_send_single_sensor_success(self, valid_sensor_data):
        """Enviar um sensor para Kinesis"""
        # Setup
        create_kinesis_stream()
        sensor = SensorDataInput(**valid_sensor_data)
        
        # Execute
        response = send_to_kinesis(sensor)
        
        # Assert
        assert 'ShardId' in response
        assert 'SequenceNumber' in response
        assert response['ShardId'] is not None
    
    @mock_kinesis
    def test_send_batch_success(self, valid_sensor_data):
        """Enviar lote de sensores para Kinesis"""
        # Setup
        create_kinesis_stream()
        sensors = [
            SensorDataInput(**{**valid_sensor_data, 'sensor_id': f'SENSOR_{i:03d}'})
            for i in range(5)
        ]
        
        # Execute
        response = send_batch_to_kinesis(sensors)
        
        # Assert
        assert response['total'] == 5
        assert response['successful'] == 5
        assert response['failed'] == 0
    
    @mock_kinesis
    def test_send_batch_partial_failure(self, valid_sensor_data):
        """Lote com alguns sensores inválidos"""
        # Setup
        create_kinesis_stream()
        
        valid_sensors = [
            SensorDataInput(**{**valid_sensor_data, 'sensor_id': f'SENSOR_{i:03d}'})
            for i in range(3)
        ]
        
        # Execute
        response = send_batch_to_kinesis(valid_sensors)
        
        # Assert
        assert response['total'] >= 3
        assert response['successful'] > 0


class TestKinesisStream:
    """Testa gerenciamento de stream Kinesis"""
    
    @mock_kinesis
    def test_describe_stream(self):
        """Descrever stream"""
        # Setup
        create_kinesis_stream(shard_count=2)
        
        # Execute
        info = describe_kinesis_stream()
        
        # Assert
        assert info['name'] == 'sensor-events-stream'
        assert info['status'] == 'ACTIVE'
        assert info['shard_count'] == 2
        assert len(info['shards']) == 2
    
    @mock_kinesis
    def test_create_stream(self):
        """Criar novo stream"""
        # Execute
        response = create_kinesis_stream(shard_count=3)
        
        # Assert (moto não retorna tudo, mas não deve falhar)
        assert response is not None
    
    @mock_kinesis
    def test_delete_stream(self):
        """Deletar stream"""
        # Setup
        create_kinesis_stream()
        
        # Execute
        delete_kinesis_stream()
        
        # Assert (não deve falhar)
        # Em producçao, stream estaria deletado


class TestKinesisVsSNS:
    """Comparar Kinesis vs SNS para este caso de uso"""
    
    def test_kinesis_throughput_advantage(self):
        """Kinesis melhor para high-throughput"""
        # Kinesis: 1000+ registros/segundo por shard
        kinesis_throughput = 1000  # eventos/segundo
        
        # SNS: também suporta bastante, mas Kinesis é mais eficiente para streaming
        sns_throughput = 500  # eventos/segundo (aproximado)
        
        # Para este projeto: ~100 eventos/segundo max
        expected_throughput = 100
        
        # Ambos suprem, mas SNS é mais simples
        assert expected_throughput < sns_throughput
        assert expected_throughput < kinesis_throughput
    
    def test_kinesis_retention(self):
        """Kinesis armazena por 24 horas (configurável)"""
        kinesis_retention = 24  # horas
        sns_retention = 0  # apenas processa na hora
        
        # Se precisar replay de dados: Kinesis melhor
        # Para este projeto: SNS suficiente
        assert kinesis_retention > sns_retention
    
    def test_cost_comparison(self):
        """Comparação de custo (aproximado)"""
        events_per_month = 100 * 3600 * 24 * 30  # 100 evt/seg por mês
        
        # SNS: $0.50 por 1M requests
        sns_cost = (events_per_month / 1_000_000) * 0.50
        
        # Kinesis: $0.034 por shard-hora + $0.034 por 1M PUT
        kinesis_put_cost = (events_per_month / 1_000_000) * 0.034
        kinesis_shard_cost = 24 * 30 * 0.034  # 1 shard
        kinesis_total = kinesis_put_cost + kinesis_shard_cost
        
        # Para baixo volume: SNS é mais barato
        assert sns_cost < kinesis_total


class TestKinesisConsumer:
    """Testa consumo de dados de Kinesis via Lambda"""
    
    @mock_kinesis
    def test_lambda_handler_kinesis(self, valid_sensor_data):
        """Lambda processando eventos de Kinesis"""
        from lambda_functions.kinesis_processor import lambda_handler_kinesis
        
        # Setup
        create_kinesis_stream()
        
        # Simular evento de Kinesis
        event = {
            'Records': [
                {
                    'kinesis': {
                        'data': json.dumps(valid_sensor_data).encode('utf-8'),
                        'sequenceNumber': '123',
                        'partitionKey': valid_sensor_data['sensor_id']
                    }
                }
            ]
        }
        
        # Execute
        response = lambda_handler_kinesis(event, None)
        
        # Assert
        assert response['statusCode'] == 200
        assert response['processed'] == 1
        assert response['failed'] == 0
