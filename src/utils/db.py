"""
DynamoDB client singleton.
Initialised once per Lambda container lifetime (cold start),
reused across warm invocations to avoid reconnection overhead.
"""

import os
import boto3
from boto3.dynamodb.conditions import Key, Attr  # re-exported for handler convenience

TABLE_NAME = os.environ["DYNAMODB_TABLE"]

# Initialised at module load time — persists across warm Lambda invocations
_dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "eu-west-2"))
table = _dynamodb.Table(TABLE_NAME)

__all__ = ["table", "TABLE_NAME", "Key", "Attr"]
