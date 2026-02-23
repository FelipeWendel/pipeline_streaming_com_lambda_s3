"""
tests/unit/test_schemas.py
Unit tests para os schemas Pydantic
"""
import pytest
from utils.schemas import (
    SensorDataInput, SensorDataEnriched, SensorStatus,
    TemperatureCategory, AlertThreshold
)


pytestmark = pytest.mark.unit


class TestSensorDataInputSchema:
    """Testes do schema de entrada"""
    
    def test_valid_sensor_data(self, sample_sensor_data):
        """Teste: Sensor data válido"""
        sensor = SensorDataInput(**sample_sensor_data)
        assert sensor.sensor_id == "SENSOR_001"
    
    def test_required_fields(self):
        """Teste: Campos obrigatórios"""
        with pytest.raises(Exception):
            SensorDataInput()  # Sem argumentos
    
    def test_temperature_bounds(self, sample_sensor_data):
        """Teste: Bounds de temperatura"""
        # Válido
        sample_sensor_data['temperature'] = -50
        SensorDataInput(**sample_sensor_data)
        
        sample_sensor_data['temperature'] = 50
        SensorDataInput(**sample_sensor_data)
        
        # Inválido
        sample_sensor_data['temperature'] = -51
        with pytest.raises(Exception):
            SensorDataInput(**sample_sensor_data)
    
    def test_humidity_percentage(self, sample_sensor_data):
        """Teste: Umidade 0-100%"""
        sample_sensor_data['humidity'] = 0
        SensorDataInput(**sample_sensor_data)
        
        sample_sensor_data['humidity'] = 100
        SensorDataInput(**sample_sensor_data)
        
        with pytest.raises(Exception):
            sample_sensor_data['humidity'] = 101
            SensorDataInput(**sample_sensor_data)
    
    def test_pressure_bounds(self, sample_sensor_data):
        """Teste: Bounds de pressão"""
        sample_sensor_data['pressure'] = 900
        SensorDataInput(**sample_sensor_data)
        
        with pytest.raises(Exception):
            sample_sensor_data['pressure'] = 1101
            SensorDataInput(**sample_sensor_data)
    
    def test_status_enum(self, sample_sensor_data):
        """Teste: Um dos status válidos"""
        for status in ["NORMAL", "WARNING", "CRITICAL"]:
            sample_sensor_data['status'] = status
            sensor = SensorDataInput(**sample_sensor_data)
            assert sensor.status.value == status
    
    def test_optional_fields_default_none(self, sample_sensor_data):
        """Teste: Campos opcionais padrão None"""
        del sample_sensor_data['battery_level']
        del sample_sensor_data['signal_strength']
        
        sensor = SensorDataInput(**sample_sensor_data)
        assert sensor.battery_level is None
        assert sensor.signal_strength is None


class TestTemperatureCategory:
    """Testes de categoria de temperatura"""
    
    def test_temperature_categories(self):
        """Teste: Valores válidos de categoria"""
        assert TemperatureCategory.COLD.value == "COLD"
        assert TemperatureCategory.NORMAL.value == "NORMAL"
        assert TemperatureCategory.WARM.value == "WARM"


class TestAlertThresholds:
    """Testes de thresholds de alertas"""
    
    def test_valid_thresholds(self, sensor_threshold_config):
        """Teste: Thresholds válidos"""
        thresholds = AlertThreshold(**sensor_threshold_config)
        assert thresholds.temperature_high == 28
        assert thresholds.temperature_low == 10
    
    def test_temperature_order_validation(self):
        """Teste: Temperatura alta > baixa"""
        # Válido
        AlertThreshold(temperature_high=28, temperature_low=10)
        
        # Inválido
        with pytest.raises(Exception):
            AlertThreshold(temperature_high=10, temperature_low=28)
