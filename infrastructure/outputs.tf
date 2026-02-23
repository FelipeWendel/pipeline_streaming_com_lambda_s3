# Terraform outputs

output "deployment_summary" {
  description = "Deployment summary"
  value = {
    sns_topic_arn = aws_sns_topic.sensor_events.arn
    s3_bucket     = aws_s3_bucket.sensor_data.id
    lambda_function = aws_lambda_function.sensor_processor.function_name
    athena_database = aws_glue_catalog_database.sensor_data.name
    dlq_url       = aws_sqs_queue.sensor_events_dlq.url
    region        = var.aws_region
    environment   = var.environment
  }
}

# Como usar:
# terraform init
# terraform plan -out=tfplan
# terraform apply tfplan
# terraform output deployment_summary
