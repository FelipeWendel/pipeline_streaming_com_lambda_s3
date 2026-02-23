FROM python:3.11-slim

WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .

# Instalar Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY sensor_simulator/ ./sensor_simulator/
COPY lambda_functions/ ./lambda_functions/
COPY utils/ ./utils/
COPY config.py .

# Variáveis de ambiente padrão
ENV PYTHONUNBUFFERED=1
ENV AWS_REGION=us-east-1

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import boto3; print('OK')" || exit 1

# Comando padrão
CMD ["python", "sensor_simulator/sensor_simulator.py"]
