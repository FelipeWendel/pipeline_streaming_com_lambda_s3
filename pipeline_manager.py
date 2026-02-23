"""
Script Auxiliar - Gerenciar Pipeline
Monitore, consulte e gerencie o pipeline
"""
import boto3
import json
from datetime import datetime, timedelta
from typing import List, Dict

class PipelineManager:
    def __init__(self, region='us-east-1', database='sensor_data_db'):
        self.region = region
        self.database = database
        
        self.s3_client = boto3.client('s3', region_name=region)
        self.lambda_client = boto3.client('lambda', region_name=region)
        self.athena_client = boto3.client('athena', region_name=region)
        self.sns_client = boto3.client('sns', region_name=region)
        self.cloudwatch = boto3.client('cloudwatch', region_name=region)
    
    def get_lambda_metrics(self, hours=1):
        """Obter métricas da função Lambda"""
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        metrics = {
            'Invocations': self._get_metric('Invocations', start_time, end_time),
            'Errors': self._get_metric('Errors', start_time, end_time),
            'Duration': self._get_metric('Duration', start_time, end_time),
            'Throttles': self._get_metric('Throttles', start_time, end_time)
        }
        return metrics
    
    def _get_metric(self, metric_name, start_time, end_time):
        """Helper para obter métrica CloudWatch"""
        try:
            response = self.cloudwatch.get_metric_statistics(
                Namespace='AWS/Lambda',
                MetricName=metric_name,
                Dimensions=[
                    {'Name': 'FunctionName', 'Value': 'sensor-data-processor'}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=300,
                Statistics=['Sum', 'Average']
            )
            return response['Datapoints']
        except Exception as e:
            print(f"Erro ao obter métrica {metric_name}: {e}")
            return []
    
    def check_s3_data(self, bucket_name: str, prefix='sensor_data/', max_keys=10):
        """Verificar dados no S3"""
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=bucket_name,
                Prefix=prefix,
                MaxKeys=max_keys
            )
            
            if 'Contents' not in response:
                print("Nenhum dado encontrado no S3")
                return None
            
            files = []
            for obj in response['Contents']:
                files.append({
                    'key': obj['Key'],
                    'size_mb': round(obj['Size'] / 1024 / 1024, 2),
                    'last_modified': obj['LastModified'].isoformat()
                })
            
            return files
        except Exception as e:
            print(f"Erro ao listar S3: {e}")
            return None
    
    def test_sns_publish(self, topic_arn: str, test_message=None):
        """Testar publicação SNS"""
        if test_message is None:
            test_message = {
                'sensor_id': 'TEST_SENSOR',
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'temperature': 22.5,
                'humidity': 65.0,
                'pressure': 1013.0,
                'location': 'TEST_FACILITY',
                'status': 'NORMAL',
                'battery_level': 100.0,
                'signal_strength': -50
            }
        
        try:
            response = self.sns_client.publish(
                TopicArn=topic_arn,
                Subject='Test Sensor Data',
                Message=json.dumps(test_message)
            )
            return {
                'success': True,
                'message_id': response['MessageId']
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def run_athena_query(self, query: str, workgroup='sensor-pipeline-workgroup'):
        """Executar query Athena"""
        try:
            response = self.athena_client.start_query_execution(
                QueryString=query,
                QueryExecutionContext={'Database': self.database},
                WorkGroup=workgroup
            )
            return {
                'query_execution_id': response['QueryExecutionId'],
                'success': True
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_query_results(self, query_execution_id: str):
        """Obter resultados de query Athena"""
        try:
            response = self.athena_client.get_query_results(
                QueryExecutionId=query_execution_id
            )
            
            # Processar resultados
            rows = response['ResultSet']['Rows']
            headers = [h['VarCharValue'] for h in rows[0]['Data']]
            
            data = []
            for row in rows[1:]:
                data.append({
                    headers[i]: cell.get('VarCharValue', '')
                    for i, cell in enumerate(row['Data'])
                })
            
            return data
        except Exception as e:
            print(f"Erro ao obter resultados: {e}")
            return None
    
    def generate_report(self):
        """Gerar relatório de status do pipeline"""
        print("\n" + "="*60)
        print("RELATÓRIO DE STATUS DO PIPELINE".center(60))
        print("="*60 + "\n")
        
        # Métricas Lambda
        print("📊 MÉTRICAS LAMBDA (Última 1 hora):")
        metrics = self.get_lambda_metrics(hours=1)
        for metric_name, data in metrics.items():
            if data:
                latest = data[-1] if data else {}
                print(f"  - {metric_name}: {latest.get('Sum', latest.get('Average', 'N/A'))}")
            else:
                print(f"  - {metric_name}: Sem dados")
        
        print("\n📁 DADOS NO S3:")
        files = self.check_s3_data('sensor-data-pipeline-bucket')
        if files:
            total_size = sum([f['size_mb'] for f in files])
            print(f"  - Arquivos: {len(files)}")
            print(f"  - Tamanho total: {round(total_size, 2)} MB")
            print(f"  - Últimos arquivos:")
            for f in files[:3]:
                print(f"    • {f['key']} ({f['size_mb']} MB)")


def main():
    """Menu interativo"""
    manager = PipelineManager()
    
    print("\n" + "="*60)
    print("GERENCIADOR DE PIPELINE SENSOR".center(60))
    print("="*60)
    
    while True:
        print("\nOpções:")
        print("1. Ver métricas Lambda")
        print("2. Verificar dados no S3")
        print("3. Testar publicação SNS")
        print("4. Executar query Athena")
        print("5. Gerar relatório completo")
        print("6. Sair")
        
        choice = input("\nEscolha uma opção (1-6): ").strip()
        
        if choice == '1':
            metrics = manager.get_lambda_metrics()
            print("\n📊 Métricas Lambda:")
            print(json.dumps(metrics, indent=2, default=str))
        
        elif choice == '2':
            files = manager.check_s3_data('sensor-data-pipeline-bucket')
            if files:
                print("\n📁 Arquivos no S3:")
                for f in files:
                    print(f"  {f['key']} - {f['size_mb']} MB - {f['last_modified']}")
        
        elif choice == '3':
            topic_arn = input("Informe o SNS Topic ARN: ").strip()
            result = manager.test_sns_publish(topic_arn)
            if result['success']:
                print(f"✅ Mensagem publicada com sucesso! ID: {result['message_id']}")
            else:
                print(f"❌ Erro: {result['error']}")
        
        elif choice == '4':
            query = input("Informe a query SQL: ").strip()
            result = manager.run_athena_query(query)
            if result['success']:
                print(f"✅ Query iniciada! ID: {result['query_execution_id']}")
                print("Aguarde alguns segundos e verifique os resultados no Athena Console")
            else:
                print(f"❌ Erro: {result['error']}")
        
        elif choice == '5':
            manager.generate_report()
        
        elif choice == '6':
            print("\nAté logo! 👋")
            break
        
        else:
            print("❌ Opção inválida!")


if __name__ == "__main__":
    main()
