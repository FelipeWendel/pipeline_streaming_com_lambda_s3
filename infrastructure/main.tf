# Terraform - Pipeline Streaming
# Alternativa para CloudFormation IaC

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  
  # Descomentar para usar remote state
  # backend "s3" {
  #   bucket         = "terraform-state-bucket"
  #   key            = "sensor-pipeline/terraform.tfstate"
  #   region         = "us-east-1"
  #   encrypt        = true
  #   dynamodb_table = "terraform-lock"
  # }
}

provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = {
      Environment = var.environment
      Project     = "sensor-pipeline"
      ManagedBy   = "terraform"
    }
  }
}

# ========================================
# S3 BUCKETS
# ========================================

resource "aws_s3_bucket" "sensor_data" {
  bucket = "${var.sensor_data_bucket}-${data.aws_caller_identity.current.account_id}"
}

resource "aws_s3_bucket_versioning" "sensor_data" {
  bucket = aws_s3_bucket.sensor_data.id
  
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "sensor_data" {
  bucket = aws_s3_bucket.sensor_data.id
  
  rule {
    id     = "transition-to-ia"
    status = "Enabled"
    
    transition {
      days          = 30
      storage_class = "STANDARD_IA"
    }
    
    transition {
      days          = 90
      storage_class = "GLACIER"
    }
  }
  
  rule {
    id     = "delete-old-versions"
    status = "Enabled"
    noncurrent_version_expiration {
      noncurrent_days = 90
    }
  }
}

resource "aws_s3_bucket_public_access_block" "sensor_data" {
  bucket = aws_s3_bucket.sensor_data.id
  
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket" "athena_results" {
  bucket = "${var.athena_bucket}-${data.aws_caller_identity.current.account_id}"
}

resource "aws_s3_bucket_lifecycle_configuration" "athena_results" {
  bucket = aws_s3_bucket.athena_results.id
  
  rule {
    id     = "delete-old-results"
    status = "Enabled"
    
    expiration {
      days = 7
    }
  }
}

# ========================================
# SNS TOPIC
# ========================================

resource "aws_sns_topic" "sensor_events" {
  name = "sensor-events"
  
  display_name = "Sensor Events Topic"
}

# ========================================
# SQS DEAD LETTER QUEUE
# ========================================

resource "aws_sqs_queue" "sensor_events_dlq" {
  name                      = "sensor-events-dlq"
  message_retention_seconds = 1209600  # 14 days
  visibility_timeout_seconds = 300
}

# ========================================
# IAM ROLES & POLICIES
# ========================================

resource "aws_iam_role" "lambda_role" {
  name = "sensor-processor-lambda-role"
  
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "lambda_basic_execution" {
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
  role       = aws_iam_role.lambda_role.name
}

resource "aws_iam_role_policy" "lambda_s3_access" {
  name = "lambda-s3-access"
  role = aws_iam_role.lambda_role.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:PutObject",
          "s3:GetObject"
        ]
        Resource = "${aws_s3_bucket.sensor_data.arn}/*"
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_sns_access" {
  name = "lambda-sns-access"
  role = aws_iam_role.lambda_role.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sns:Publish"
        ]
        Resource = aws_sns_topic.sensor_events.arn
      }
    ]
  })
}

# ========================================
# LAMBDA FUNCTION
# ========================================

resource "aws_lambda_function" "sensor_processor" {
  filename         = "lambda_function.zip"
  function_name    = "sensor-data-processor"
  role            = aws_iam_role.lambda_role.arn
  handler         = "process_sensor_data.lambda_handler"
  runtime         = "python3.11"
  timeout         = var.lambda_timeout
  memory_size     = var.lambda_memory
  
  environment {
    variables = {
      S3_BUCKET_NAME = aws_s3_bucket.sensor_data.id
      ENVIRONMENT    = var.environment
    }
  }
  
  depends_on = [
    aws_iam_role_policy_attachment.lambda_basic_execution,
    aws_iam_role_policy.lambda_s3_access
  ]
}

# ========================================
# SNS SUBSCRIPTION
# ========================================

resource "aws_sns_topic_subscription" "sensor_processor" {
  topic_arn            = aws_sns_topic.sensor_events.arn
  protocol             = "lambda"
  endpoint             = aws_lambda_function.sensor_processor.arn
  filter_policy_scope  = "MessageAttributes"
}

resource "aws_lambda_permission" "sns_invoke" {
  statement_id  = "AllowExecutionFromSNS"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.sensor_processor.function_name
  principal     = "sns.amazonaws.com"
  source_arn    = aws_sns_topic.sensor_events.arn
}

# ========================================
# ATHENA
# ========================================

resource "aws_glue_catalog_database" "sensor_data" {
  name = "sensor_data_db"
}

resource "aws_athena_workgroup" "sensor_pipeline" {
  name = "sensor-pipeline-workgroup"
  
  configuration {
    result_configuration {
      output_location = "s3://${aws_s3_bucket.athena_results.id}/"
    }
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true
  }
}

# ========================================
# CLOUDWATCH ALARMS
# ========================================

resource "aws_cloudwatch_metric_alarm" "lambda_errors" {
  alarm_name          = "sensor-processor-lambda-errors"
  alarm_description   = "Alert when Lambda errors > 5"
  comparison_operator = "GreaterThanOrEqualToThreshold"
  evaluation_periods  = 1
  metric_name         = "Errors"
  namespace           = "AWS/Lambda"
  period              = 300
  statistic           = "Sum"
  threshold           = 5
  
  dimensions = {
    FunctionName = aws_lambda_function.sensor_processor.function_name
  }
}

# ========================================
# KINESIS STREAM (Alternative to SNS)
# ========================================

resource "aws_kinesis_stream" "sensor_events" {
  name             = "sensor-events-stream"
  retention_period = 24  # 24 horas
  
  stream_mode_details {
    stream_mode = "ON_DEMAND"  # Auto-scaling
  }
  
  tags = {
    Name = "Sensor Events Stream"
  }
}

resource "aws_lambda_event_source_mapping" "kinesis_to_lambda" {
  event_source_arn  = aws_kinesis_stream.sensor_events.arn
  function_name     = aws_lambda_function.sensor_processor.function_name
  enabled           = false  # Desabilitar por padrão (usar SNS ao invés)
  batch_size        = 100
  starting_position = "LATEST"
}

# ========================================
# DATA SOURCES
# ========================================

data "aws_caller_identity" "current" {}

# ========================================
# OUTPUTS
# ========================================

output "sns_topic_arn" {
  description = "SNS Topic ARN para enviar eventos"
  value       = aws_sns_topic.sensor_events.arn
}

output "kinesis_stream_arn" {
  description = "Kinesis Stream ARN (alternativa)"
  value       = aws_kinesis_stream.sensor_events.arn
}

output "kinesis_stream_name" {
  description = "Kinesis Stream Name"
  value       = aws_kinesis_stream.sensor_events.name
}

output "s3_bucket_name" {
  description = "S3 Bucket para dados de sensores"
  value       = aws_s3_bucket.sensor_data.id
}

output "lambda_function_arn" {
  description = "ARN da função Lambda"
  value       = aws_lambda_function.sensor_processor.arn
}

output "athena_database" {
  description = "Database Athena"
  value       = aws_glue_catalog_database.sensor_data.name
}

output "dlq_url" {
  description = "URL do DLQ"
  value       = aws_sqs_queue.sensor_events_dlq.url
}
