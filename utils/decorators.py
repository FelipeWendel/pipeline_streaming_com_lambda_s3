"""
Decorators - Retry, circuit breaker e outras utilidades
"""
import time
import functools
from typing import Callable, Any, Optional, Type
from utils.exceptions import RetryException, CircuitBreakerException
from utils.logger import logger


def retry(
    max_retries: int = 3,
    delay_seconds: float = 1,
    backoff_factor: float = 2,
    exceptions: tuple = (Exception,),
    on_retry: Optional[Callable] = None
):
    """
    Decorator para retry com exponential backoff
    
    Args:
        max_retries: Número máximo de tentativas
        delay_seconds: Delay inicial em segundos
        backoff_factor: Multiplicador para delay (exponential backoff)
        exceptions: Tuple de exceções que acionam retry
        on_retry: Callback executado em cada retry
        
    Example:
        @retry(max_retries=3, delay_seconds=1)
        def my_function():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            current_delay = delay_seconds
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"Erro em {func.__name__}, tentando novamente",
                            attempt=attempt + 1,
                            max_retries=max_retries,
                            delay_seconds=current_delay,
                            error=str(e)
                        )
                        
                        if on_retry:
                            on_retry(attempt + 1, e)
                        
                        time.sleep(current_delay)
                        current_delay *= backoff_factor
                    else:
                        logger.error(
                            f"Falha final em {func.__name__} após {max_retries} tentativas",
                            error=str(e)
                        )
            
            raise RetryException(
                f"Função {func.__name__} falhou após {max_retries} tentativas",
                retries=max_retries,
                last_error=last_exception
            )
        
        return wrapper
    return decorator


class CircuitBreaker:
    """
    Circuit Breaker pattern - evita chamar serviço com falha
    
    Estados:
    - CLOSED: Normal, passa requests
    - OPEN: Muitas falhas, bloqueia requests
    - HALF_OPEN: Testando se serviço se recuperou
    """
    
    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        recovery_timeout: int = 60
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Executa função através do circuit breaker"""
        
        if self.state == "OPEN":
            if self._should_attempt_reset():
                self.state = "HALF_OPEN"
                logger.info(f"Circuit breaker {self.name} em HALF_OPEN")
            else:
                raise CircuitBreakerException(
                    f"Circuit breaker {self.name} está OPEN",
                    service=self.name,
                    failures=self.failure_count
                )
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _on_success(self):
        """Callback em sucesso"""
        self.failure_count = 0
        if self.state == "HALF_OPEN":
            self.state = "CLOSED"
            logger.info(f"Circuit breaker {self.name} FECHADO (recuperado)")
    
    def _on_failure(self):
        """Callback em falha"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            logger.error(
                f"Circuit breaker {self.name} ABERTO",
                failures=self.failure_count
            )
    
    def _should_attempt_reset(self) -> bool:
        """Verifica se deve tentar recuperar"""
        if not self.last_failure_time:
            return True
        elapsed = time.time() - self.last_failure_time
        return elapsed >= self.recovery_timeout


def circuit_breaker(
    name: str,
    failure_threshold: int = 5,
    recovery_timeout: int = 60
):
    """
    Decorator para circuit breaker
    
    Args:
        name: Nome do serviço
        failure_threshold: Número de falhas para abrir
        recovery_timeout: Timeout antes de tentar recuperar
        
    Example:
        @circuit_breaker("s3", failure_threshold=5)
        def upload_to_s3():
            pass
    """
    cb = CircuitBreaker(name, failure_threshold, recovery_timeout)
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            return cb.call(func, *args, **kwargs)
        
        wrapper.circuit_breaker = cb
        return wrapper
    
    return decorator


def timeout(seconds: int):
    """
    Decorator para timeout em função (Unix only)
    
    Args:
        seconds: Timeout em segundos
        
    Example:
        @timeout(30)
        def long_operation():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            import signal
            
            def timeout_handler(signum, frame):
                from utils.exceptions import TimeoutException
                raise TimeoutException(
                    f"Função {func.__name__} excedeu timeout",
                    duration_seconds=seconds,
                    operation=func.__name__
                )
            
            # Só funciona em Unix/Linux
            try:
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(seconds)
                result = func(*args, **kwargs)
                signal.alarm(0)
                return result
            except AttributeError:
                # Windows não suporta SIGALRM
                logger.warning("Timeout decorator não disponível em Windows")
                return func(*args, **kwargs)
        
        return wrapper
    
    return decorator
