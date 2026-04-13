output "api_url" {
  description = "Base URL for the API — append /items to start making requests"
  value       = "https://${aws_api_gateway_rest_api.main.id}.execute-api.${var.aws_region}.amazonaws.com/${aws_api_gateway_stage.prod.stage_name}"
}

output "dynamodb_table_name" {
  description = "DynamoDB table name"
  value       = aws_dynamodb_table.items.name
}

output "lambda_role_arn" {
  description = "IAM role ARN shared by all Lambda functions"
  value       = aws_iam_role.lambda_exec.arn
}

output "sns_alarm_topic_arn" {
  description = "SNS topic ARN for CloudWatch alarms"
  value       = aws_sns_topic.alarms.arn
}
