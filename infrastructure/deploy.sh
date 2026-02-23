#!/bin/bash
#
# Script para fazer deploy da infraestrutura CloudFormation
#

set -e

# Configurações
STACK_NAME="sensor-pipeline-stack"
REGION="us-east-1"
TEMPLATE_FILE="cloudformation_template.yaml"
ENVIRONMENT="production"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}=== Deploy Pipeline Sensor (Lambda + S3 + Athena) ===${NC}\n"

# Validar template
echo -e "${YELLOW}[1/4] Validando template CloudFormation...${NC}"
aws cloudformation validate-template \
    --template-body file://$TEMPLATE_FILE \
    --region $REGION \
    > /dev/null && echo -e "${GREEN}✓ Template válido${NC}\n" || \
    { echo -e "${RED}✗ Erro na validação do template${NC}"; exit 1; }

# Criar ou atualizar stack
echo -e "${YELLOW}[2/4] Iniciando deploy... (Isso pode levar alguns minutos)${NC}"

if aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    > /dev/null 2>&1; then
    
    echo "Stack existe. Atualizando..."
    aws cloudformation update-stack \
        --stack-name $STACK_NAME \
        --template-body file://$TEMPLATE_FILE \
        --parameters ParameterKey=EnvironmentName,ParameterValue=$ENVIRONMENT \
        --capabilities CAPABILITY_NAMED_IAM \
        --region $REGION
    
    OPERATION="UPDATE"
else
    echo "Criando novo stack..."
    aws cloudformation create-stack \
        --stack-name $STACK_NAME \
        --template-body file://$TEMPLATE_FILE \
        --parameters ParameterKey=EnvironmentName,ParameterValue=$ENVIRONMENT \
        --capabilities CAPABILITY_NAMED_IAM \
        --region $REGION
    
    OPERATION="CREATE"
fi

# Aguardar conclusão
echo -e "${YELLOW}[3/4] Aguardando conclusão do ${OPERATION}...${NC}"
aws cloudformation wait stack-${OPERATION,,}_complete \
    --stack-name $STACK_NAME \
    --region $REGION && \
    echo -e "${GREEN}✓ Stack ${OPERATION} com sucesso${NC}\n" || \
    { echo -e "${RED}✗ Erro no ${OPERATION} do stack${NC}"; exit 1; }

# Obter outputs
echo -e "${YELLOW}[4/4] Obtaining stack outputs...${NC}\n"
aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[*].[OutputKey,OutputValue]' \
    --output table

echo -e "\n${GREEN}=== Deploy Concluído com Sucesso ===${NC}"
echo -e "\nPróximos passos:"
echo "1. Atualize as credenciais AWS no sensor_simulator/sensor_simulator.py"
echo "2. Execute o simulador: python sensor_simulator/sensor_simulator.py"
echo "3. Verifique os dados no S3"
echo "4. Execute as queries no Athena"
