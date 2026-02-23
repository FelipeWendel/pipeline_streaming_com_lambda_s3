"""
Simulador Local de Sensores
Simula eventos localmente sem precisar de AWS para testes
"""
import json
import random
import time
from datetime import datetime
from typing import Dict

class LocalSensorSimulator:
    def __init__(self, num_sensors: int = 5, output_file: str = "sensor_data.jsonl"):
        """
        Inicializa o simulador local de sensores
        
        Args:
            num_sensors: Número de sensores
            output_file: Arquivo para salvar dados (formato JSONL)
        """
        self.num_sensors = num_sensors
        self.output_file = output_file
        self.sensor_ids = [f"SENSOR_{str(i).zfill(3)}" for i in range(1, num_sensors + 1)]
    
    def generate_sensor_data(self) -> Dict:
        """Gera dados realistas de sensores"""
        sensor_id = random.choice(self.sensor_ids)
        
        data = {
            "sensor_id": sensor_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "temperature": round(random.uniform(15, 30), 2),
            "humidity": round(random.uniform(30, 90), 2),
            "pressure": round(random.uniform(1000, 1020), 2),
            "location": f"FACILITY_{sensor_id.split('_')[1]}",
            "status": random.choice(["NORMAL", "WARNING", "CRITICAL"]),
            "battery_level": round(random.uniform(20, 100), 1),
            "signal_strength": random.randint(-100, -30)
        }
        
        return data
    
    def save_to_file(self, sensor_data: Dict):
        """Salva dados em arquivo JSONL"""
        with open(self.output_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(sensor_data) + '\n')
    
    def start_simulation(self, interval_seconds: int = 2, num_records: int = 100):
        """
        Inicia simulação local gerando N registros
        
        Args:
            interval_seconds: Intervalo entre eventos
            num_records: Quantidade total de registros a gerar
        """
        print(f"Iniciando simulador local...")
        print(f"Gerando {num_records} registros de sensores")
        print(f"Salvando em: {self.output_file}\n")
        
        try:
            for i in range(1, num_records + 1):
                sensor_data = self.generate_sensor_data()
                self.save_to_file(sensor_data)
                
                if i % 10 == 0:
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    print(f"[{timestamp}] {i}/{num_records} registros gerados")
                
                time.sleep(interval_seconds)
            
            print(f"\n✓ Simulação concluída! {num_records} registros salvos em {self.output_file}")
            
        except KeyboardInterrupt:
            print(f"\n✗ Simulação interrompida em {i-1} registros")


if __name__ == "__main__":
    simulator = LocalSensorSimulator(
        num_sensors=5,
        output_file="sensor_data.jsonl"
    )
    
    # Gerar 500 registros para teste local
    simulator.start_simulation(
        interval_seconds=0.1,  # Rápido para testes locais
        num_records=500
    )
