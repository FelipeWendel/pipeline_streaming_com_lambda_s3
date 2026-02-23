.PHONY: help install test lint format clean deploy simulate all

# Variáveis
PYTHON := python
PIP := pip
PYTEST := pytest
BLACK := black
PYLINT := pylint
MYPY := mypy

# Cores para output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
NC := \033[0m # No Color

help: ## Mostra esta ajuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(YELLOW)%-30s$(NC) %s\n", $$1, $$2}'

install: ## Instala dependências
	@echo "$(YELLOW)Instalando dependências...$(NC)"
	$(PIP) install -r requirements.txt
	@echo "$(GREEN)✓ Dependências instaladas$(NC)"

test: ## Roda todos os testes
	@echo "$(YELLOW)Executando testes...$(NC)"
	$(PYTEST) tests/ -v --cov=. --cov-report=html
	@echo "$(GREEN)✓ Testes concluídos$(NC)"

test-unit: ## Roda apenas testes unitários
	@echo "$(YELLOW)Executando testes unitários...$(NC)"
	$(PYTEST) tests/unit -v --cov=sensor_simulator,lambda_functions,utils

test-integration: ## Roda apenas testes de integração
	@echo "$(YELLOW)Executando testes de integração...$(NC)"
	$(PYTEST) tests/integration -v

test-coverage: ## Gera relatório de cobertura
	@echo "$(YELLOW)Gerando relatório de cobertura...$(NC)"
	$(PYTEST) tests/ --cov=. --cov-report=html --cov-report=term
	@echo "$(GREEN)✓ Relatório gerado em htmlcov/index.html$(NC)"

lint: ## Executa linting com pylint
	@echo "$(YELLOW)Analisando código com pylint...$(NC)"
	$(PYLINT) sensor_simulator/ lambda_functions/ utils/ --exit-zero
	@echo "$(GREEN)✓ Análise concluída$(NC)"

mypy: ## Verifica tipos com mypy
	@echo "$(YELLOW)Verificando tipos com mypy...$(NC)"
	$(MYPY) sensor_simulator/ lambda_functions/ utils/ --ignore-missing-imports
	@echo "$(GREEN)✓ Verificação de tipos concluída$(NC)"

format: ## Formata código com black
	@echo "$(YELLOW)Formatando código com black...$(NC)"
	$(BLACK) . --line-length=100
	@echo "$(GREEN)✓ Código formatado$(NC)"

format-check: ## Verifica formatação sem modificar
	@echo "$(YELLOW)Verificando formatação...$(NC)"
	$(BLACK) --check . --line-length=100
	@echo "$(GREEN)✓ Formatação OK$(NC)"

clean: ## Remove arquivos temporários
	@echo "$(YELLOW)Limpando arquivos temporários...$(NC)"
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	rm -f .coverage coverage.xml
	@echo "$(GREEN)✓ Arquivos temporários removidos$(NC)"

docker-build: ## Constrói imagem Docker
	@echo "$(YELLOW)Construindo imagem Docker...$(NC)"
	docker build -t sensor-pipeline:latest .
	@echo "$(GREEN)✓ Imagem construída$(NC)"

docker-run: ## Roda container Docker
	@echo "$(YELLOW)Iniciando container...$(NC)"
	docker run -it --rm sensor-pipeline:latest
	@echo "$(GREEN)✓ Container finalizado$(NC)"

docker-compose-up: ## Inicia stack completo com docker-compose
	@echo "$(YELLOW)Iniciando docker-compose...$(NC)"
	docker-compose up -d
	@echo "$(GREEN)✓ Stack iniciado$(NC)"
	@echo "Acesse:"
	@echo "  LocalStack: http://localhost:4566"
	@echo "  API REST: http://localhost:8000"
	@echo "  WebSocket Dashboard: http://localhost:5000"

docker-compose-down: ## Para stack docker-compose
	@echo "$(YELLOW)Parando docker-compose...$(NC)"
	docker-compose down
	@echo "$(GREEN)✓ Stack parado$(NC)"

docker-compose-logs: ## Mostra logs do docker-compose
	docker-compose logs -f

api-start: ## Inicia API REST Flask
	@echo "$(YELLOW)Iniciando API REST...$(NC)"
	$(PYTHON) api/app.py

websocket-start: ## Inicia WebSocket Dashboard
	@echo "$(YELLOW)Iniciando WebSocket Dashboard...$(NC)"
	@echo "Acesse: http://localhost:5000"
	$(PYTHON) api/websocket_dashboard.py

test-kinesis: ## Testa Kinesis integration
	@echo "$(YELLOW)Testando Kinesis...$(NC)"
	$(PYTEST) tests/unit/test_kinesis.py -v

kinesis-describe: ## Descreve stream Kinesis
	@echo "$(YELLOW)Descrevendo Kinesis stream...$(NC)"
	aws kinesis describe-stream --stream-name sensor-events-stream

kinesis-put-record: ## Envia registro teste ao Kinesis
	@echo "$(YELLOW)Enviando registro teste ao Kinesis...$(NC)"
	aws kinesis put-record \
		--stream-name sensor-events-stream \
		--data '{"sensor_id":"TEST","temperature":25.5}' \
		--partition-key TEST

simulate: ## Roda simulador de sensores
	@echo "$(YELLOW)Iniciando simulador de sensores...$(NC)"
	$(PYTHON) sensor_simulator/sensor_simulator.py

simulate-local: ## Roda simulador local (sem AWS)
	@echo "$(YELLOW)Iniciando simulador local...$(NC)"
	$(PYTHON) sensor_simulator/local_simulator.py

deploy-infra: ## Deploy da infraestrutura CloudFormation
	@echo "$(YELLOW)Fazendo deploy da infraestrutura...$(NC)"
	cd infrastructure && ./deploy.sh

deploy-lambda: ## Deploy apenas da função Lambda
	@echo "$(YELLOW)Fazendo deploy da função Lambda...$(NC)"
	cd lambda_functions && \
	pip install -r requirements.txt -t package/ && \
	cp process_sensor_data.py package/ && \
	cd package && zip -r ../lambda_function.zip . && cd .. && \
	aws lambda update-function-code --function-name sensor-data-processor --zip-file fileb://lambda_function.zip
	@echo "$(GREEN)✓ Lambda atualizado$(NC)"

monitor: ## Monitora pipeline
	@echo "$(YELLOW)Iniciando monitor do pipeline...$(NC)"
	$(PYTHON) pipeline_manager.py

all: clean install lint test ## Executa clean, install, lint e test

setup: ## Setup inicial do projeto
	@echo "$(YELLOW)Setup inicial do projeto...$(NC)"
	@echo "1. Instalando dependências..."
	$(MAKE) install
	@echo "2. Verificando código..."
	$(MAKE) lint
	@echo "3. Executando testes..."
	$(MAKE) test-unit
	@echo "$(GREEN)✓ Setup completo!$(NC)"
	@echo "\nPróximos passos:"
	@echo "  - Configure variáveis de ambiente: cp .env.example .env"
	@echo "  - Deploy local: make docker-compose-up"
	@echo "  - Deploy AWS: make deploy-infra"

.DEFAULT_GOAL := help
