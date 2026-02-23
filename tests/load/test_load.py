"""
tests/load/test_load.py
Load tests com Locust para testar sob pressão
"""
import pytest
from locust import HttpUser, task, between
from datetime import datetime
import json
import random


pytestmark = pytest.mark.load


class SensorUser(HttpUser):
    """Simula usuário enviando dados de sensor"""
    wait_time = between(1, 3)  # Espera 1-3s entre requests
    
    @task(3)  # Peso 3 - executado 3x mais que tasks com peso 1
    def send_sensor_data(self):
        """Task: Enviar dados de sensor"""
        sensor_data = {
            "sensor_id": f"SENSOR_{random.randint(1, 100):03d}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "temperature": round(random.uniform(15, 30), 2),
            "humidity": round(random.uniform(30, 90), 2),
            "pressure": round(random.uniform(1000, 1020), 2),
            "location": f"FACILITY_{random.randint(1, 10)}",
            "status": random.choice(["NORMAL", "WARNING", "CRITICAL"])
        }
        
        # Simular POST para API Gateway (não existente ainda)
        # self.client.post("/sensor", json=sensor_data)
        pass
    
    @task(1)  # Peso 1
    def query_athena(self):
        """Task: Consultar Athena"""
        # Simular GET para resultados
        # self.client.get("/results")
        pass


class LoadTest:
    """Load test configuración"""
    
    # Parâmetros do teste
    num_users = 100  # Número de usuários simultâneos
    spawn_rate = 10  # Usuários por segundo
    run_time = 300  # 5 minutos
    
    # Limites de performance
    max_response_time = 1000  # ms
    max_failure_rate = 0.05  # 5%


# Para rodar locust:
# locust -f tests/load/test_load.py --host=http://localhost:8000
