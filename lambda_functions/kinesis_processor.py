"""
Kinesis Streaming Integration - Alternativa ao SNS
Para casos de high-throughput (100k+ eventos/segundo)
"""
import boto3
import json
import os
from datetime import datetime
from uuid import uuid4
from utils.schemas import SensorDataInput, validate_sensor_data
from utils.logger import logger
from utils.decorators import retry, circuit_breaker

# Kinesis client
kinesis_client = boto3.client('kinesis', region_name=os.getenv('AWS_REGION', 'us-east-1'))
KINESIS_STREAM_NAME = os.getenv('KINESIS_STREAM_NAME', 'sensor-events-stream')


@retry(max_retries=3, delay_seconds=1, backoff_factor=2)
@circuit_breaker(name='kinesis', failure_threshold=5, recovery_timeout=60)
def send_to_kinesis(sensor: SensorDataInput) -> dict:
    """
    Publica dados de sensor em Kinesis Stream
    
    Args:
        sensor: Dados validados do sensor
    
    Returns:
        Resposta do Kinesis (ShardId, SequenceNumber)
    
    Raises:
        CircuitBreakerException: Se Kinesis falha continuamente
        RetryException: Se todas as tentativas de retry falharem
    """
    try:
        # Usar sensor_id como partition key (distribui entre shards)
        response = kinesis_client.put_record(
            StreamName=KINESIS_STREAM_NAME,
            Data=json.dumps(sensor.dict()),
            PartitionKey=sensor.sensor_id,
            ExplicitHashKey=None,
            SequenceNumberForOrdering=None
        )
        
        logger.info(
            "Sensor published to Kinesis",
            sensor_id=sensor.sensor_id,
            shard_id=response['ShardId'],
            sequence_number=response['SequenceNumber']
        )
        
        return response
    
    except Exception as e:
        logger.error(
            "Kinesis publish error",
            sensor_id=sensor.sensor_id,
            error=str(e)
        )
        raise


def send_batch_to_kinesis(sensors: list) -> dict:
    """
    Publica lote de sensores em Kinesis (usando PutRecords)
    Mais eficiente que enviar um por um
    
    Args:
        sensors: Lista de SensorDataInput validados
    
    Returns:
        Resposta do Kinesis com FailedRecordCount
    """
    try:
        records = [
            {
                'Data': json.dumps(sensor.dict()),
                'PartitionKey': sensor.sensor_id
            }
            for sensor in sensors
        ]
        
        response = kinesis_client.put_records(
            StreamName=KINESIS_STREAM_NAME,
            Records=records
        )
        
        failed_count = response['FailedRecordCount']
        successful_count = len(sensors) - failed_count
        
        logger.info(
            "Batch published to Kinesis",
            total=len(sensors),
            successful=successful_count,
            failed=failed_count
        )
        
        # Se houver falhas, retornar para retry
        if failed_count > 0:
            logger.warning(
                "Some Kinesis records failed",
                failed_records=response['Records']
            )
        
        return {
            'total': len(sensors),
            'successful': successful_count,
            'failed': failed_count,
            'kinesis_response': response
        }
    
    except Exception as e:
        logger.error(
            "Kinesis batch error",
            count=len(sensors),
            error=str(e)
        )
        raise


def get_kinesis_iterator(shard_id: str, shard_iterator_type: str = 'LATEST') -> str:
    """
    Obtém iterator para ler de um shard
    
    Types: TRIM_HORIZON (início), LATEST (final), AT_SEQUENCE_NUMBER, AFTER_SEQUENCE_NUMBER, AT_TIMESTAMP
    """
    response = kinesis_client.get_shard_iterator(
        StreamName=KINESIS_STREAM_NAME,
        ShardId=shard_id,
        ShardIteratorType=shard_iterator_type
    )
    return response['ShardIterator']


def read_from_kinesis(shard_iterator: str, limit: int = 100) -> list:
    """
    Lê registros de um shard
    
    Args:
        shard_iterator: Iterator obtido de get_kinesis_iterator
        limit: Número máximo de registros (max 100)
    
    Returns:
        Lista de registros (records)
    """
    response = kinesis_client.get_records(
        ShardIterator=shard_iterator,
        Limit=limit
    )
    
    records = []
    for record in response['Records']:
        try:
            sensor_data = json.loads(record['Data'])
            records.append({
                'sensor_id': sensor_data.get('sensor_id'),
                'timestamp': sensor_data.get('timestamp'),
                'sequence_number': record['SequenceNumber'],
                'data': sensor_data
            })
        except json.JSONDecodeError:
            logger.error("Failed to decode Kinesis record", record=record)
    
    return records, response.get('NextShardIterator')


def create_kinesis_stream(shard_count: int = 1) -> dict:
    """
    Cria um novo Kinesis stream (útil para testes)
    
    Args:
        shard_count: Número de shards (padrão: 1)
    
    Returns:
        Resposta da criação
    """
    try:
        response = kinesis_client.create_stream(
            StreamName=KINESIS_STREAM_NAME,
            ShardCount=shard_count
        )
        logger.info(f"Stream '{KINESIS_STREAM_NAME}' created", shard_count=shard_count)
        return response
    except kinesis_client.exceptions.ResourceInUseException:
        logger.info(f"Stream '{KINESIS_STREAM_NAME}' already exists")
        return {'StreamDescription': {'StreamName': KINESIS_STREAM_NAME}}


def delete_kinesis_stream() -> dict:
    """Remove Kinesis stream (útil para cleanup de testes)"""
    try:
        response = kinesis_client.delete_stream(StreamName=KINESIS_STREAM_NAME)
        logger.info(f"Stream '{KINESIS_STREAM_NAME}' deleted")
        return response
    except Exception as e:
        logger.error(f"Error deleting stream: {str(e)}")
        raise


def describe_kinesis_stream() -> dict:
    """Retorna informações do stream (status, shards, etc)"""
    response = kinesis_client.describe_stream(StreamName=KINESIS_STREAM_NAME)
    stream = response['StreamDescription']
    
    return {
        'name': stream['StreamName'],
        'status': stream['StreamStatus'],
        'creation_timestamp': stream['StreamCreationTimestamp'],
        'shard_count': len(stream['Shards']),
        'shards': [
            {
                'id': shard['ShardId'],
                'status': shard['ShardStatus'],
                'hash_range': {
                    'start': shard['HashKeyRange']['StartingHashKey'],
                    'end': shard['HashKeyRange']['EndingHashKey']
                }
            }
            for shard in stream['Shards']
        ]
    }


def scale_kinesis_stream(target_shard_count: int) -> dict:
    """
    Escalona stream ajustando número de shards
    
    Nota: AWS leva alguns minutos para completar a escalação
    """
    current_info = describe_kinesis_stream()
    current_count = current_info['shard_count']
    
    if target_shard_count == current_count:
        logger.info(f"Stream already has {current_count} shards")
        return current_info
    
    logger.info(
        "Scaling Kinesis stream",
        current_shards=current_count,
        target_shards=target_shard_count
    )
    
    try:
        response = kinesis_client.update_shard_count(
            StreamName=KINESIS_STREAM_NAME,
            TargetShardCount=target_shard_count
        )
        logger.info("Scaling initiated", response=response)
        return response
    except Exception as e:
        logger.error(f"Scaling error: {str(e)}")
        raise


# Lambda handler para processar eventos de Kinesis
def lambda_handler_kinesis(event, context):
    """
    AWS Lambda handler para processar registros de Kinesis
    
    Configurar como consumer do stream via Lambda Event Source Mapping
    """
    logger.info("Kinesis Lambda handler triggered", record_count=len(event['Records']))
    
    processed = 0
    failed = 0
    
    for record in event['Records']:
        try:
            # Decode base64 + JSON
            payload = json.loads(record['kinesis']['data'])
            
            # Validar
            sensor = validate_sensor_data(payload)
            
            # Processar (ex: enrichir, persistir, etc)
            logger.info("Kinesis record processed", sensor_id=sensor.sensor_id)
            
            processed += 1
        
        except Exception as e:
            failed += 1
            logger.error(
                "Failed to process Kinesis record",
                sequence_number=record['kinesis']['sequenceNumber'],
                error=str(e)
            )
    
    logger.info(
        "Kinesis handler completed",
        processed=processed,
        failed=failed
    )
    
    return {
        'statusCode': 200,
        'processed': processed,
        'failed': failed
    }
