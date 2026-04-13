# ── Zip the source directory ──────────────────────────────────────────────────
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = local.lambda_source_dir
  output_path = "${path.module}/../dist/lambda.zip"
}

# ── IAM Role — shared across all Lambda functions ─────────────────────────────
resource "aws_iam_role" "lambda_exec" {
  name = "${local.name_prefix}-lambda-exec"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "lambda_exec" {
  name = "${local.name_prefix}-lambda-policy"
  role = aws_iam_role.lambda_exec.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "CloudWatchLogs"
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      },
      {
        Sid    = "DynamoDB"
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:GetItem",
          "dynamodb:UpdateItem",
          "dynamodb:DeleteItem",
          "dynamodb:Scan",
          "dynamodb:Query"
        ]
        Resource = aws_dynamodb_table.items.arn
      },
      {
        Sid    = "XRay"
        Effect = "Allow"
        Action = [
          "xray:PutTraceSegments",
          "xray:PutTelemetryRecords"
        ]
        Resource = "*"
      }
    ]
  })
}

# ── CloudWatch Log Group — shared, 30-day retention ───────────────────────────
resource "aws_cloudwatch_log_group" "lambda" {
  name              = "/aws/lambda/${local.name_prefix}"
  retention_in_days = 30
}

# ── Lambda Functions — one per CRUD operation ─────────────────────────────────
resource "aws_lambda_function" "create_item" {
  function_name    = "${local.name_prefix}-create-item"
  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  role             = aws_iam_role.lambda_exec.arn
  handler          = "handlers/create_item.handler"
  runtime          = "python3.12"
  timeout          = var.lambda_timeout
  memory_size      = var.lambda_memory

  tracing_config { mode = "Active" }

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.items.name
      ENVIRONMENT    = var.environment
    }
  }
}

resource "aws_lambda_function" "get_item" {
  function_name    = "${local.name_prefix}-get-item"
  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  role             = aws_iam_role.lambda_exec.arn
  handler          = "handlers/get_item.handler"
  runtime          = "python3.12"
  timeout          = var.lambda_timeout
  memory_size      = var.lambda_memory

  tracing_config { mode = "Active" }

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.items.name
      ENVIRONMENT    = var.environment
    }
  }
}

resource "aws_lambda_function" "list_items" {
  function_name    = "${local.name_prefix}-list-items"
  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  role             = aws_iam_role.lambda_exec.arn
  handler          = "handlers/list_items.handler"
  runtime          = "python3.12"
  timeout          = var.lambda_timeout
  memory_size      = var.lambda_memory

  tracing_config { mode = "Active" }

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.items.name
      ENVIRONMENT    = var.environment
    }
  }
}

resource "aws_lambda_function" "update_item" {
  function_name    = "${local.name_prefix}-update-item"
  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  role             = aws_iam_role.lambda_exec.arn
  handler          = "handlers/update_item.handler"
  runtime          = "python3.12"
  timeout          = var.lambda_timeout
  memory_size      = var.lambda_memory

  tracing_config { mode = "Active" }

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.items.name
      ENVIRONMENT    = var.environment
    }
  }
}

resource "aws_lambda_function" "delete_item" {
  function_name    = "${local.name_prefix}-delete-item"
  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  role             = aws_iam_role.lambda_exec.arn
  handler          = "handlers/delete_item.handler"
  runtime          = "python3.12"
  timeout          = var.lambda_timeout
  memory_size      = var.lambda_memory

  tracing_config { mode = "Active" }

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.items.name
      ENVIRONMENT    = var.environment
    }
  }
}
