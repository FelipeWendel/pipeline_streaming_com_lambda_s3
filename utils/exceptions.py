"""
Custom Exceptions - Exceções personalizadas do pipeline
Permite tratamento granular de erros em diferentes camadas
"""


class PipelineException(Exception):
    """Exceção base do pipeline"""
    pass


class SensorValidationException(PipelineException):
    """Erro na validação de dados do sensor"""
    
    def __init__(self, message: str, sensor_id: str = None, validation_errors: dict = None):
        self.message = message
        self.sensor_id = sensor_id
        self.validation_errors = validation_errors or {}
        super().__init__(self.message)


class S3UploadException(PipelineException):
    """Erro ao fazer upload no S3"""
    
    def __init__(self, message: str, bucket: str = None, key: str = None, original_error: Exception = None):
        self.message = message
        self.bucket = bucket
        self.key = key
        self.original_error = original_error
        super().__init__(self.message)


class SNSPublishException(PipelineException):
    """Erro ao publicar em SNS"""
    
    def __init__(self, message: str, topic_arn: str = None, original_error: Exception = None):
        self.message = message
        self.topic_arn = topic_arn
        self.original_error = original_error
        super().__init__(self.message)


class LambdaInvocationException(PipelineException):
    """Erro ao invocar função Lambda"""
    
    def __init__(self, message: str, function_name: str = None, payload: dict = None):
        self.message = message
        self.function_name = function_name
        self.payload = payload
        super().__init__(self.message)


class AthenaQueryException(PipelineException):
    """Erro ao executar query Athena"""
    
    def __init__(self, message: str, query_id: str = None, query_string: str = None):
        self.message = message
        self.query_id = query_id
        self.query_string = query_string
        super().__init__(self.message)


class RetryException(PipelineException):
    """Erro após exaurir tentativas de retry"""
    
    def __init__(self, message: str, retries: int = 0, last_error: Exception = None):
        self.message = message
        self.retries = retries
        self.last_error = last_error
        super().__init__(f"{message} (após {retries} tentativas)")


class CircuitBreakerException(PipelineException):
    """Circuit breaker aberto (muitas falhas)"""
    
    def __init__(self, message: str, service: str = None, failures: int = 0):
        self.message = message
        self.service = service
        self.failures = failures
        super().__init__(self.message)


class ConfigurationException(PipelineException):
    """Erro na configuração/variáveis de ambiente"""
    
    def __init__(self, message: str, missing_vars: list = None):
        self.message = message
        self.missing_vars = missing_vars or []
        super().__init__(self.message)


class TimeoutException(PipelineException):
    """Timeout na operação"""
    
    def __init__(self, message: str, duration_seconds: float = None, operation: str = None):
        self.message = message
        self.duration_seconds = duration_seconds
        self.operation = operation
        super().__init__(self.message)
