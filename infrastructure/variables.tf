# Terraform Variables

variable "aws_region" {
  description = "AWS Region"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
  
  validation {
    condition     = contains(["development", "staging", "production"], var.environment)
    error_message = "Environment must be development, staging, or production."
  }
}

variable "sensor_data_bucket" {
  description = "S3 bucket name for sensor data"
  type        = string
  default     = "sensor-data-pipeline-bucket"
}

variable "athena_bucket" {
  description = "S3 bucket name for Athena results"
  type        = string
  default     = "athena-query-results-bucket"
}

variable "lambda_timeout" {
  description = "Lambda function timeout in seconds"
  type        = number
  default     = 60
  
  validation {
    condition     = var.lambda_timeout >= 1 && var.lambda_timeout <= 900
    error_message = "Lambda timeout must be between 1 and 900 seconds."
  }
}

variable "lambda_memory" {
  description = "Lambda function memory in MB"
  type        = number
  default     = 256
  
  validation {
    condition     = contains([128, 256, 512, 1024, 2048, 3008, 10240], var.lambda_memory)
    error_message = "Lambda memory must be a valid value."
  }
}

variable "num_sensors" {
  description = "Number of sensors to simulate"
  type        = number
  default     = 5
  
  validation {
    condition     = var.num_sensors >= 1 && var.num_sensors <= 1000
    error_message = "Number of sensors must be between 1 and 1000."
  }
}

variable "enable_encryption" {
  description = "Enable KMS encryption for S3"
  type        = bool
  default     = true
}

variable "enable_versioning" {
  description = "Enable versioning for S3 buckets"
  type        = bool
  default     = true
}

variable "tags" {
  description = "Additional tags to apply to resources"
  type        = map(string)
  default     = {}
}
