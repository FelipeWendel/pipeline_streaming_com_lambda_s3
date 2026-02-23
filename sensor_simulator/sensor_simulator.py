"""
Simulador de Sensores em Tempo Real
Envia dados de sensores para SNS que dispara a função Lambda
"""
import json
import random
import time
from datetime import datetime
import boto3
from typing import Dict, List

class SensorSimulator:
    def __init__(self, sns_topic_arn: str, num_sensors: int = 5):
        """
        Inicializa o simulador de sensores
        
        Args:
            sns_topic_arn: ARN do tópico SNS
            num_sensors: Número de sensores a simular
        """
        self.sns_client = boto3.client('sns', region_name='us-east-1')
        self.sns_topic_arn = sns_topic_arn
        self.num_sensors = num_sensors
        self.sensor_ids = [f"SENSOR_{str(i).zfill(3)}" for i in range(1, num_sensors + 1)]
    
    def generate_sensor_data(self) -> Dict:
        """
        Gera dados de um sensor aleatório
        
        Returns:
            Dict com dados do sensor (temperature, humidity, pressure)
        """
        sensor_id = random.choice(self.sensor_ids)
        
        # Simula dados realistas de sensores
        data = {
            "sensor_id": sensor_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "temperature": round(random.uniform(15, 30), 2),  # 15-30°C
            "humidity": round(random.uniform(30, 90), 2),      # 30-90%
            "pressure": round(random.uniform(1000, 1020), 2),  # 1000-1020 hPa
            "location": f"FACILITY_{sensor_id.split('_')[1]}",
            "status": random.choice(["NORMAL", "WARNING", "CRITICAL"])
        }
        
        return data
    
    def send_to_sns(self, sensor_data: Dict) -> str:
        """
        Envia dados do sensor para o SNS
        
        Args:
            sensor_data: Dados do sensor
            
        Returns:
            MessageId da publicação
        """
        try:
            response = self.sns_client.publish(
                TopicArn=self.sns_topic_arn,
                Subject='Sensor Data Event',
                Message=json.dumps(sensor_data)
            )
            return response['MessageId']
        except Exception as e:
            print(f"Erro ao enviar para SNS: {e}")
            return None
    
    def start_simulation(self, interval_seconds: int = 5, duration_minutes: int = None):
        """
        Inicia a simulação contínua de sensores
        
        Args:
            interval_seconds: Intervalo entre envios de dados
            duration_minutes: Duração da simulação em minutos (None = infinito)
        """
        print(f"Iniciando simulador com {self.num_sensors} sensores...")
        print(f"Intervalo: {interval_seconds} segundos")
        
        start_time = time.time()
        count = 0
        
        try:
            while True:
                # Verifica duração máxima se especificada
                if duration_minutes and (time.time() - start_time) > (duration_minutes * 60):
                    print(f"\nSimulação finalizada após {duration_minutes} minutos")
                    break
                
                # Gera e envia dados
                sensor_data = self.generate_sensor_data()
                message_id = self.send_to_sns(sensor_data)
                count += 1
                
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                status_icon = "✓" if message_id else "✗"
                print(f"[{timestamp}] {status_icon} #{count} - {sensor_data['sensor_id']}: "
                      f"T={sensor_data['temperature']}°C, H={sensor_data['humidity']}%, "
                      f"Status={sensor_data['status']}")
                
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print(f"\n\nSimulação interrompida. {count} eventos enviados.")


if __name__ == "__main__":
    # Configuração
    SNS_TOPIC_ARN = "arn:aws:sns:us-east-1:123456789012:sensor-events"  # Substituir com seu ARN
    NUM_SENSORS = 5
    INTERVAL = 5  # segundos
    
    # Criar e iniciar simulador
    simulator = SensorSimulator(
        sns_topic_arn=SNS_TOPIC_ARN,
        num_sensors=NUM_SENSORS
    )
    
    # Simular por 30 minutos (remover duration_minutes para simular infinitamente)
    simulator.start_simulation(
        interval_seconds=INTERVAL,
        duration_minutes=30
    )
