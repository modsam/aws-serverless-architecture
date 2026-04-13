# AWS Serverless Architecture

A fully serverless backend built with **AWS Lambda**, **API Gateway**, and **DynamoDB**, provisioned end-to-end with **Terraform** across 15+ resources. Designed for repeatable, version-controlled deployments with zero server management.

---

## Architecture

```
Client
  │
  ▼
API Gateway (REST API)
  │
  ├── POST   /items      ──► Lambda: create_item   ──► DynamoDB
  ├── GET    /items      ──► Lambda: list_items    ──► DynamoDB
  ├── GET    /items/{id} ──► Lambda: get_item      ──► DynamoDB
  ├── PUT    /items/{id} ──► Lambda: update_item   ──► DynamoDB
  └── DELETE /items/{id} ──► Lambda: delete_item   ──► DynamoDB

Lambda functions → CloudWatch Logs (structured logging)
Lambda functions → X-Ray (distributed tracing)
API Gateway     → CloudWatch Metrics (4xx/5xx alarms via SNS)
Secrets         → AWS Secrets Manager (retrieved at cold start)
State           → Terraform remote state in S3 + DynamoDB lock table
```

---

## Tech Stack

| Layer | Service |
|---|---|
| Compute | AWS Lambda (Python 3.12) |
| API | Amazon API Gateway (REST) |
| Database | Amazon DynamoDB (on-demand) |
| IaC | Terraform ≥ 1.6 |
| CI/CD | GitHub Actions |
| Observability | CloudWatch Logs, X-Ray, CloudWatch Alarms |
| Secrets | AWS Secrets Manager |
| State | S3 + DynamoDB (Terraform remote backend) |

---

## Repository Structure

```
aws-serverless-architecture/
├── .github/
│   └── workflows/
│       ├── ci.yml          # Lint, test, and plan on every PR
│       └── deploy.yml      # Apply and deploy on merge to main
├── src/
│   ├── handlers/
│   │   ├── create_item.py
│   │   ├── get_item.py
│   │   ├── list_items.py
│   │   ├── update_item.py
│   │   └── delete_item.py
│   └── utils/
│       ├── response.py     # Shared API Gateway response builder
│       └── db.py           # DynamoDB client singleton
├── tests/
│   ├── test_create_item.py
│   ├── test_get_item.py
│   └── test_list_items.py
├── terraform/
│   ├── main.tf             # Provider, backend, locals
│   ├── lambda.tf           # Lambda functions + IAM roles
│   ├── api_gateway.tf      # REST API, resources, methods, deployment
│   ├── dynamodb.tf         # Table, GSIs, TTL, backups
│   ├── monitoring.tf       # CloudWatch alarms, X-Ray, log groups
│   ├── variables.tf
│   └── outputs.tf
├── requirements.txt
├── requirements-dev.txt
└── .gitignore
```

---

## Quick Start

### Prerequisites
- AWS CLI configured (`aws configure`)
- Terraform ≥ 1.6
- Python 3.12

### Deploy

```bash
# 1. Clone the repo
git clone https://github.com/modsam/aws-serverless-architecture.git
cd aws-serverless-architecture

# 2. Initialise Terraform
cd terraform
terraform init

# 3. Review the plan
terraform plan -var="environment=dev"

# 4. Deploy (creates all 15+ resources)
terraform apply -var="environment=dev"
```

Terraform outputs the API Gateway base URL on completion:
```
api_url = "https://abc123.execute-api.eu-west-2.amazonaws.com/prod"
```

### Test the API

```bash
API_URL="https://abc123.execute-api.eu-west-2.amazonaws.com/prod"

# Create an item
curl -X POST "$API_URL/items" \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Item", "description": "Created via API"}'

# List all items
curl "$API_URL/items"

# Get a specific item
curl "$API_URL/items/{id}"
```

---

## Terraform Resources (15+)

| Resource | Count | Purpose |
|---|---|---|
| `aws_lambda_function` | 5 | One per CRUD operation |
| `aws_iam_role` | 1 | Shared Lambda execution role |
| `aws_iam_role_policy` | 1 | DynamoDB + CloudWatch + X-Ray permissions |
| `aws_api_gateway_rest_api` | 1 | REST API |
| `aws_api_gateway_resource` | 2 | `/items` and `/items/{id}` |
| `aws_api_gateway_method` | 5 | GET, POST, PUT, DELETE, GET (by ID) |
| `aws_api_gateway_integration` | 5 | Lambda proxy integrations |
| `aws_api_gateway_deployment` | 1 | Triggers new stage on changes |
| `aws_api_gateway_stage` | 1 | `prod` stage with logging |
| `aws_dynamodb_table` | 1 | Items table (on-demand) |
| `aws_cloudwatch_log_group` | 1 | Centralised Lambda log retention |
| `aws_cloudwatch_metric_alarm` | 2 | 4xx and 5xx error rate alarms |
| `aws_sns_topic` | 1 | Alarm notifications |
| `aws_lambda_permission` | 5 | Allow API Gateway to invoke each Lambda |

**Total: 32 resources**

---

## Design Decisions

- **On-demand DynamoDB billing** — no capacity planning required; scales to zero when idle
- **Lambda proxy integration** — API Gateway passes the full request to Lambda; routing logic lives in code, not in the console
- **Shared IAM role** — all Lambdas share one execution role with least-privilege permissions; no over-permissioned per-function roles
- **Structured logging** — all handlers emit JSON logs for easy CloudWatch Insights queries
- **X-Ray tracing** — end-to-end request tracing across API Gateway and Lambda
- **Terraform remote state** — S3 backend with DynamoDB locking prevents concurrent apply conflicts in team environments

---

## Certifications and Context

Built as a hands-on portfolio project demonstrating AWS serverless patterns.  
AWS Certified Solutions Architect Associate · HashiCorp Terraform Associate (003)
