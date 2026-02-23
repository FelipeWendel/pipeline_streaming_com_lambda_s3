"""
Pydantic Models - Schema Validation para Dados de Sensores
Valida entrada, saída e estrutura de dados em todo o pipeline
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime
from enum import Enum


class SensorStatus(str, Enum):
    """Status possível de um sensor"""
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class TemperatureCategory(str, Enum):
    """Categoria de temperatura"""
    COLD = "COLD"
    NORMAL = "NORMAL"
    WARM = "WARM"


class SensorDataInput(BaseModel):
    """Schema para dados brutos de entrada do sensor"""
    sensor_id: str = Field(..., min_length=1, description="ID único do sensor")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    temperature: float = Field(..., ge=-50, le=50, description="Temperatura em °C")
    humidity: float = Field(..., ge=0, le=100, description="Umidade em %")
    pressure: float = Field(..., ge=900, le=1100, description="Pressão em hPa")
    location: str = Field(..., min_length=1, description="Localização do sensor")
    status: SensorStatus = Field(default=SensorStatus.NORMAL, description="Status do sensor")
    battery_level: Optional[float] = Field(default=None, ge=0, le=100, description="Nível de bateria em %")
    signal_strength: Optional[int] = Field(default=None, ge=-120, le=0, description="Força de sinal em dBm")
    
    @validator('timestamp')
    def validate_timestamp(cls, v):
        """Validar formato ISO 8601"""
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
        except ValueError:
            raise ValueError('Timestamp deve estar em formato ISO 8601')
        return v
    
    @validator('sensor_id')
    def validate_sensor_id(cls, v):
        """Sensor ID deve ser alfanumérico"""
        if not v.replace('_', '').isalnum():
            raise ValueError('sensor_id deve conter apenas letras, números e underscore')
        return v
    
    class Config:
        use_enum_values = False
        json_schema_extra = {
            "example": {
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
        }


class SensorDataEnriched(SensorDataInput):
    """Schema para dados processados/enriquecidos"""
    temp_category: TemperatureCategory = Field(description="Categoria de temperatura")
    alerts: List[str] = Field(default_factory=list, description="Lista de alertas")
    has_alerts: bool = Field(default=False, description="Tem alertas?")
    processed_at: Optional[str] = Field(None, description="Timestamp do processamento")
    processing_status: Optional[str] = Field(None, description="Status do processamento")


class SensorDataS3(SensorDataEnriched):
    """Schema para dados salvos no S3"""
    s3_key: Optional[str] = Field(None, description="Chave no S3 onde foi salvo")
    s3_bucket: Optional[str] = Field(None, description="Bucket do S3")


class BatchOfSensors(BaseModel):
    """Schema para múltiplos sensores"""
    sensors: List[SensorDataInput] = Field(..., min_items=1, description="Lista de dados de sensores")
    
    class Config:
        json_schema_extra = {
            "example": {
                "sensors": [
                    {
                        "sensor_id": "SENSOR_001",
                        "timestamp": "2026-02-22T14:30:00Z",
                        "temperature": 22.5,
                        "humidity": 65.3,
                        "pressure": 1013.2,
                        "location": "FACILITY_1",
                        "status": "NORMAL"
                    }
                ]
            }
        }


class AlertThreshold(BaseModel):
    """Schema para thresholds de alertas"""
    temperature_high: float = Field(default=28, description="Temperatura máxima")
    temperature_low: float = Field(default=10, description="Temperatura mínima")
    humidity_high: float = Field(default=80, description="Umidade máxima")
    humidity_low: float = Field(default=20, description="Umidade mínima")
    pressure_high: float = Field(default=1020, description="Pressão máxima")
    pressure_low: float = Field(default=990, description="Pressão mínima")
    battery_low: float = Field(default=30, description="Bateria baixa em %")
    signal_weak: int = Field(default=-90, description="Sinal fraco em dBm")
    
    @validator('temperature_high')
    def validate_temp_order(cls, v, values):
        """Temperatura alta deve ser maior que baixa"""
        if 'temperature_low' in values and v <= values['temperature_low']:
            raise ValueError('temperature_high deve ser maior que temperature_low')
        return v


class AthenaQueryResult(BaseModel):
    """Schema para resultados de query Athena"""
    query_id: str = Field(description="ID da query no Athena")
    status: str = Field(description="Status: QUEUED, RUNNING, SUCCEEDED, FAILED")
    output_location: Optional[str] = Field(None, description="Localização dos resultados no S3")
    rows_scanned: Optional[int] = Field(None, description="Linhas scaneadas")
    data_scanned_bytes: Optional[int] = Field(None, description="Bytes scaneados")
    execution_time_ms: Optional[int] = Field(None, description="Tempo de execução em ms")


class ConfigSchema(BaseModel):
    """Schema para variáveis de configuração"""
    aws_region: str = Field(default="us-east-1")
    sns_topic_arn: str = Field(...)
    s3_bucket: str = Field(...)
    athena_database: str = Field(default="sensor_data_db")
    athena_workgroup: str = Field(default="sensor-pipeline-workgroup")
    lambda_timeout: int = Field(default=60, ge=1, le=900)
    lambda_memory: int = Field(default=256, ge=128, le=10240)
    num_sensors: int = Field(default=5, ge=1, le=1000)


def validate_sensor_data(data: dict) -> SensorDataInput:
    """
    Valida dados brutos de sensor
    
    Args:
        data: Dicionário com dados do sensor
        
    Returns:
        SensorDataInput validado
        
    Raises:
        ValueError: Se dados inválidos
    """
    try:
        return SensorDataInput(**data)
    except Exception as e:
        raise ValueError(f"Validação falhou: {str(e)}")


def validate_enriched_data(data: dict) -> SensorDataEnriched:
    """Valida dados enriquecidos"""
    return SensorDataEnriched(**data)
