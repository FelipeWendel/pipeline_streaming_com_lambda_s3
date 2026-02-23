"""
API Gateway - REST API para enviar dados de sensores
Alternative ao simulador: permite enviar dados via HTTP
"""
from flask import Flask, request, jsonify
from pydantic import ValidationError
import boto3
import json
from utils.schemas import SensorDataInput, validate_sensor_data
from utils.exceptions import SensorValidationException
from utils.logger import logger
import os

app = Flask(__name__)

# AWS clients
sns_client = boto3.client('sns', region_name=os.getenv('AWS_REGION', 'us-east-1'))
SNS_TOPIC_ARN = os.getenv('SNS_TOPIC_ARN')

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return {
        'status': 'healthy',
        'service': 'sensor-pipeline-api',
        'version': '1.0'
    }, 200


@app.route('/api/v1/sensor', methods=['POST'])
def send_sensor_data():
    """
    POST /api/v1/sensor
    Recebe dados de sensor e publica em SNS
    
    Body:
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
    """
    try:
        # Validar JSON
        data = request.get_json()
        if not data:
            return {'error': 'Request body must be JSON'}, 400
        
        # Validar schema
        sensor = validate_sensor_data(data)
        
        # Publicar em SNS
        response = sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject='Sensor Data Event (API)',
            Message=json.dumps(sensor.dict())
        )
        
        logger.info(
            "Sensor data received via API",
            sensor_id=sensor.sensor_id,
            message_id=response['MessageId']
        )
        
        return {
            'success': True,
            'message': 'Sensor data received',
            'sensor_id': sensor.sensor_id,
            'message_id': response['MessageId']
        }, 202  # Accepted
    
    except ValidationError as e:
        logger.error(
            "Validation error",
            errors=e.errors()
        )
        return {
            'error': 'Validation error',
            'details': e.errors()
        }, 400
    
    except Exception as e:
        logger.error(
            "API error",
            error=str(e)
        )
        return {
            'error': 'Internal server error'
        }, 500


@app.route('/api/v1/sensors/batch', methods=['POST'])
def send_batch_sensors():
    """
    POST /api/v1/sensors/batch
    Recebe lote de sensores
    
    Body:
    {
        "sensors": [
            {...sensor1...},
            {...sensor2...}
        ]
    }
    """
    try:
        data = request.get_json()
        sensors = data.get('sensors', [])
        
        if not sensors:
            return {'error': 'sensors array must not be empty'}, 400
        
        # Validar e enviar cada sensor
        results = []
        for sensor_data in sensors:
            try:
                sensor = validate_sensor_data(sensor_data)
                
                response = sns_client.publish(
                    TopicArn=SNS_TOPIC_ARN,
                    Subject='Sensor Data Event (Batch)',
                    Message=json.dumps(sensor.dict())
                )
                
                results.append({
                    'sensor_id': sensor.sensor_id,
                    'status': 'sent',
                    'message_id': response['MessageId']
                })
            except ValidationError as e:
                results.append({
                    'sensor_id': sensor_data.get('sensor_id'),
                    'status': 'failed',
                    'error': e.errors()
                })
        
        logger.info(
            "Batch received",
            total=len(sensors),
            sent=len([r for r in results if r['status'] == 'sent']),
            failed=len([r for r in results if r['status'] == 'failed'])
        )
        
        return {
            'success': True,
            'total': len(sensors),
            'results': results
        }, 202
    
    except Exception as e:
        logger.error("Batch error", error=str(e))
        return {'error': 'Internal server error'}, 500


@app.route('/api/v1/status', methods=['GET'])
def get_status():
    """Retorna status do pipeline"""
    try:
        # Verificar SNS
        sns_response = sns_client.get_topic_attributes(TopicArn=SNS_TOPIC_ARN)
        
        return {
            'status': 'operational',
            'sns_topic': SNS_TOPIC_ARN,
            'sns_subscriptions': sns_response['Attributes']['SubscriptionsPending']
        }, 200
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }, 500


@app.errorhandler(404)
def not_found(error):
    """404 handler"""
    return {
        'error': 'Endpoint not found',
        'path': request.path
    }, 404


@app.errorhandler(405)
def method_not_allowed(error):
    """405 handler"""
    return {
        'error': 'Method not allowed',
        'method': request.method,
        'path': request.path
    }, 405


if __name__ == '__main__':
    # Validar configuração
    if not SNS_TOPIC_ARN:
        raise ValueError("SNS_TOPIC_ARN environment variable must be set")
    
    # Rodar servidor
    app.run(
        host='0.0.0.0',
        port=8000,
        debug=os.getenv('FLASK_ENV') == 'development'
    )
