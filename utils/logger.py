"""
Structured Logging - Logging JSON estruturado para melhor observabilidade
Facilita parsing e busca em CloudWatch e ferramentas de log aggregation
"""
import json
import logging
import sys
from datetime import datetime
from typing import Any, Dict, Optional


class JSONFormatter(logging.Formatter):
    """Formatter que converte logs para JSON estruturado"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Formata record como JSON"""
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Adicionar exceção se houver
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Adicionar extra fields
        if hasattr(record, 'extra_fields'):
            log_data.update(record.extra_fields)
        
        return json.dumps(log_data, default=str)


class StructuredLogger:
    """Logger com suporte a structured logging JSON"""
    
    def __init__(self, name: str, level: str = "INFO"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Configurar handler
        handler = logging.StreamHandler(sys.stdout)
        formatter = JSONFormatter()
        handler.setFormatter(formatter)
        
        # Remove handlers anteriores
        self.logger.handlers.clear()
        self.logger.addHandler(handler)
    
    def _log_with_context(self, level: int, message: str, **kwargs):
        """Log com contexto adicional"""
        record = self.logger.makeRecord(
            self.logger.name,
            level,
            None,
            0,
            message,
            (),
            None
        )
        record.extra_fields = kwargs
        self.logger.handle(record)
    
    def info(self, message: str, **kwargs):
        """Log nível INFO"""
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log nível ERROR"""
        self._log_with_context(logging.ERROR, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log nível WARNING"""
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log nível DEBUG"""
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log nível CRITICAL"""
        self._log_with_context(logging.CRITICAL, message, **kwargs)


def setup_logging(name: str = __name__, level: str = "INFO") -> StructuredLogger:
    """
    Setup logging estruturado para um módulo
    
    Args:
        name: Nome do logger
        level: Nível de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        StructuredLogger configurado
    """
    return StructuredLogger(name, level)


# Logger global
logger = setup_logging("sensor_pipeline")
