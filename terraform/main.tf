terraform {
  required_version = ">= 1.6"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.0"
    }
  }

  # Remote state — uncomment for team use
  # backend "s3" {
  #   bucket         = "your-terraform-state-bucket"
  #   key            = "aws-serverless-architecture/terraform.tfstate"
  #   region         = "eu-west-2"
  #   dynamodb_table = "terraform-state-lock"
  #   encrypt        = true
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "aws-serverless-architecture"
      Environment = var.environment
      ManagedBy   = "terraform"
      Repository  = "github.com/modsam/aws-serverless-architecture"
    }
  }
}

locals {
  name_prefix = "serverless-${var.environment}"

  # Path to Lambda source — zipped by the archive provider
  lambda_source_dir = "${path.module}/../src"

  handlers = {
    create_item = { handler = "handlers/create_item.handler", method = "POST",   resource = "items" }
    get_item    = { handler = "handlers/get_item.handler",    method = "GET",    resource = "item"  }
    list_items  = { handler = "handlers/list_items.handler",  method = "GET",    resource = "items" }
    update_item = { handler = "handlers/update_item.handler", method = "PUT",    resource = "item"  }
    delete_item = { handler = "handlers/delete_item.handler", method = "DELETE", resource = "item"  }
  }
}
