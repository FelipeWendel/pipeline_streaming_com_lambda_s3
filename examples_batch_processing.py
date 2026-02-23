"""
Exemplo: Processamento Batch com Athena
Demonstra como exportar dados processados
"""
import boto3
import pandas as pd
from datetime import datetime

class AthenaProcessor:
    def __init__(self, database, output_location, region='us-east-1'):
        self.athena = boto3.client('athena', region_name=region)
        self.s3 = boto3.client('s3', region_name=region)
        self.database = database
        self.output_location = output_location
    
    def execute_query(self, query, workgroup='primary'):
        """Executa query e aguarda resultado"""
        response = self.athena.start_query_execution(
            QueryString=query,
            QueryExecutionContext={'Database': self.database},
            ResultConfiguration={'OutputLocation': self.output_location},
            WorkGroup=workgroup
        )
        
        query_id = response['QueryExecutionId']
        self._wait_for_query(query_id)
        return query_id
    
    def _wait_for_query(self, query_id, max_attempts=60):
        """Aguarda conclusão da query"""
        for attempt in range(max_attempts):
            response = self.athena.get_query_execution(QueryExecutionId=query_id)
            status = response['QueryExecution']['Status']['State']
            
            if status in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
                return status
            
            if attempt % 5 == 0:
                print(f"  Aguardando... ({status})")
            
            __import__('time').sleep(1)
        
        raise TimeoutError(f"Query {query_id} timeout")
    
    def download_results(self, query_id, output_file='results.csv'):
        """Baixa resultados para arquivo local"""
        # Obter metadados da execução
        response = self.athena.get_query_execution(QueryExecutionId=query_id)
        output_location = response['QueryExecution']['ResultConfiguration']['OutputLocation']
        
        # Extrair bucket e key
        s3_path = output_location.replace('s3://', '')
        bucket, key = s3_path.split('/', 1)
        
        # Download
        self.s3.download_file(bucket, key, output_file)
        print(f"Resultados salvos em: {output_file}")
        
        # Carregar com pandas
        df = pd.read_csv(output_file)
        return df
    
    def export_daily_summary(self, date=None):
        """Exporta resumo diário dos dados"""
        if date is None:
            date = datetime.now().date()
        
        year, month, day = date.strftime('%Y'), date.strftime('%m'), date.strftime('%d')
        
        query = f"""
        SELECT 
            sensor_id,
            location,
            COUNT(*) as readings,
            ROUND(AVG(temperature), 2) as avg_temp,
            ROUND(AVG(humidity), 2) as avg_humidity,
            COUNT_IF(has_alerts) as alerts_count,
            MIN(timestamp) as first_reading,
            MAX(timestamp) as last_reading
        FROM sensor_data
        WHERE year = '{year}' 
          AND month = '{month}' 
          AND day = '{day}'
        GROUP BY sensor_id, location
        """
        
        print(f"Executando query para {date}...")
        query_id = self.execute_query(query, workgroup='sensor-pipeline-workgroup')
        
        print("Baixando resultados...")
        output_file = f"sensor_summary_{date}.csv"
        df = self.download_results(query_id, output_file)
        
        print(f"\nResumo de {date}:")
        print(df.to_string())
        
        return df


# ==========================================
# EXEMPLOS DE USO
# ==========================================

if __name__ == "__main__":
    processor = AthenaProcessor(
        database='sensor_data_db',
        output_location='s3://athena-query-results-123456789012/',  # Ajustar
        region='us-east-1'
    )
    
    # Exemplo 1: Query simples
    print("Exemplo 1: Temperatura média")
    query = """
    SELECT 
        sensor_id,
        ROUND(AVG(temperature), 2) as avg_temperature,
        COUNT(*) as readings
    FROM sensor_data
    GROUP BY sensor_id
    LIMIT 10
    """
    
    query_id = processor.execute_query(query, workgroup='sensor-pipeline-workgroup')
    df = processor.download_results(query_id, 'temperature_summary.csv')
    print(df)
    
    # Exemplo 2: Resumo diário
    print("\nExemplo 2: Resumo diário")
    processor.export_daily_summary()
    
    # Exemplo 3: Análise histórica
    print("\nExemplo 3: Análise histórica (últimos 7 dias)")
    query = """
    SELECT 
        CONCAT(year, '-', month, '-', day) as date,
        COUNT(*) as total_readings,
        COUNT_IF(status='CRITICAL') as critical_count,
        ROUND(AVG(temperature), 2) as avg_temp
    FROM sensor_data
    WHERE CAST(CONCAT(year, month, day) AS BIGINT) >= 
          CAST(DATE_FORMAT(DATE_ADD('day', -7, CURRENT_DATE), '%Y%m%d') AS BIGINT)
    GROUP BY year, month, day
    ORDER BY year DESC, month DESC, day DESC
    """
    
    query_id = processor.execute_query(query, workgroup='sensor-pipeline-workgroup')
    df = processor.download_results(query_id, 'historical_analysis.csv')
    print(df)
