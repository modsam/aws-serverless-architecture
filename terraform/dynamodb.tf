# ── DynamoDB Table ────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "items" {
  name         = "${local.name_prefix}-items"
  billing_mode = var.dynamodb_billing_mode
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  # TTL — items can self-expire by setting a 'ttl' attribute (Unix timestamp)
  ttl {
    attribute_name = "ttl"
    enabled        = true
  }

  # Point-in-time recovery — enables restore to any second in the last 35 days
  point_in_time_recovery {
    enabled = true
  }

  # Encryption at rest using AWS-managed key
  server_side_encryption {
    enabled = true
  }

  tags = {
    Name = "${local.name_prefix}-items"
  }
}
