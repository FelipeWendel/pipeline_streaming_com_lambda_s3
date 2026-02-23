"""
Função Lambda - Processa eventos de sensores e grava no S3
Disparada por SNS quando recebe dados de sensores
"""
import json
import boto3
import gzip
from datetime import datetime
from typing import Dict, List
import base64
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3_client = boto3.client('s3')


class SensorDataProcessor:
    def __init__(self, bucket_name: str):
        """Inicializa o processador de dados"""
        self.bucket_name = bucket_name
        self.partition_pattern = "sensor_data/year={}/month={}/day={}/hour={}/data_{}.json"
    
    def extract_sensor_data(self, event: Dict) -> Dict:
        """
        Extrai dados do sensor do evento SNS
        
        Args:
            event: Evento SNS com dados do sensor
            
        Returns:
            Dados estruturados do sensor
        """
        try:
            # SNS entrega o mensagem em Records > Sns > Message
            sns_message = event['Records'][0]['Sns']['Message']
            sensor_data = json.loads(sns_message)
            
            # Adiciona metadados de processamento
            sensor_data['processed_at'] = datetime.utcnow().isoformat() + "Z"
            sensor_data['processing_status'] = 'SUCCESS'
            
            return sensor_data
        except Exception as e:
            logger.error(f"Erro ao extrair dados do sensor: {e}")
            raise
    
    def enrich_sensor_data(self, sensor_data: Dict) -> Dict:
        """
        Enriquece os dados do sensor com análises básicas
        
        Args:
            sensor_data: Dados brutos do sensor
            
        Returns:
            Dados enriquecidos
        """
        # Classificar temperatura
        temp = sensor_data['temperature']
        if temp < 18:
            sensor_data['temp_category'] = 'COLD'
        elif temp < 25:
            sensor_data['temp_category'] = 'NORMAL'
        else:
            sensor_data['temp_category'] = 'WARM'
        
        # Alertas
        alerts = []
        if sensor_data['temperature'] > 28:
            alerts.append('HIGH_TEMPERATURE')
        if sensor_data['humidity'] > 80:
            alerts.append('HIGH_HUMIDITY')
        if sensor_data['status'] in ['WARNING', 'CRITICAL']:
            alerts.append(f'STATUS_{sensor_data["status"]}')
        
        sensor_data['alerts'] = alerts
        sensor_data['has_alerts'] = len(alerts) > 0
        
        return sensor_data
    
    def generate_s3_key(self, sensor_data: Dict) -> str:
        """
        Gera chave particionada para o S3 (Year/Month/Day/Hour)
        Facilita consultas no Athena
        
        Args:
            sensor_data: Dados do sensor com timestamp
            
        Returns:
            Chave particionada para S3
        """
        try:
            timestamp = datetime.fromisoformat(sensor_data['timestamp'].replace('Z', '+00:00'))
            year = timestamp.strftime('%Y')
            month = timestamp.strftime('%m')
            day = timestamp.strftime('%d')
            hour = timestamp.strftime('%H')
            minute = timestamp.strftime('%M%S')
            
            key = self.partition_pattern.format(year, month, day, hour, minute)
            return key
        except Exception as e:
            logger.error(f"Erro ao gerar chave S3: {e}")
            # Fallback: usar chave simples
            return f"sensor_data/raw/{datetime.utcnow().isoformat()}.json"
    
    def save_to_s3(self, sensor_data: Dict) -> Dict:
        """
        Salva dados do sensor no S3 com compressão
        
        Args:
            sensor_data: Dados processados do sensor
            
        Returns:
            Resultado da operação (sucesso/erro)
        """
        try:
            key = self.generate_s3_key(sensor_data)
            
            # Comprime os dados para economizar espaço
            data_json = json.dumps(sensor_data)
            data_bytes = data_json.encode('utf-8')
            compressed_data = gzip.compress(data_bytes)
            
            # Upload para S3
            s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key + '.gz',
                Body=compressed_data,
                ContentType='application/json',
                ContentEncoding='gzip',
                Metadata={
                    'sensor_id': sensor_data['sensor_id'],
                    'location': sensor_data['location'],
                    'timestamp': sensor_data['timestamp']
                }
            )
            
            logger.info(f"Dados salvos em S3: {key}.gz")
            
            return {
                'success': True,
                'key': key + '.gz',
                'sensor_id': sensor_data['sensor_id']
            }
        except Exception as e:
            logger.error(f"Erro ao salvar em S3: {e}")
            raise


def lambda_handler(event, context):
    """
    Handler principal da função Lambda
    
    Args:
        event: Evento SNS com dados do sensor
        context: Contexto Lambda
        
    Returns:
        Resposta com status do processamento
    """
    try:
        logger.info(f"Evento recebido: {json.dumps(event)}")
        
        # Configurar bucket S3 (pode vir de variável de ambiente)
        BUCKET_NAME = "sensor-data-pipeline-bucket"  # Substituir com seu bucket
        
        processor = SensorDataProcessor(BUCKET_NAME)
        
        # Pipeline de processamento
        sensor_data = processor.extract_sensor_data(event)
        sensor_data = processor.enrich_sensor_data(sensor_data)
        result = processor.save_to_s3(sensor_data)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Dados do sensor processados com sucesso',
                'result': result
            })
        }
    
    except Exception as e:
        logger.error(f"Erro no processamento: {str(e)}", exc_info=True)
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'Erro ao processar dados do sensor',
                'error': str(e)
            })
        }
