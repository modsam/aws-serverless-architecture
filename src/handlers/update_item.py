"""
PUT /items/{id} — Update an existing item.
Uses a conditional update to prevent overwriting a non-existent item.
"""

import json
import logging
from datetime import datetime, timezone

from boto3.dynamodb.conditions import Attr
from botocore.exceptions import ClientError

from utils.db import table
from utils.response import success, not_found, bad_request, error

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event: dict, context) -> dict:
    item_id = (event.get("pathParameters") or {}).get("id")

    logger.info(json.dumps({
        "action": "update_item",
        "item_id": item_id,
        "request_id": context.aws_request_id,
    }))

    if not item_id:
        return not_found()

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return bad_request("Request body must be valid JSON")

    # Build update expression dynamically from provided fields
    updatable = {k: v for k, v in body.items() if k in ("name", "description")}
    if not updatable:
        return bad_request("Provide at least one of: name, description")

    updatable["updatedAt"] = datetime.now(timezone.utc).isoformat()

    update_expr = "SET " + ", ".join(f"#{k} = :{k}" for k in updatable)
    expr_names = {f"#{k}": k for k in updatable}
    expr_values = {f":{k}": v for k, v in updatable.items()}

    try:
        result = table.update_item(
            Key={"id": item_id},
            UpdateExpression=update_expr,
            ExpressionAttributeNames=expr_names,
            ExpressionAttributeValues=expr_values,
            ConditionExpression=Attr("id").exists(),  # fail if item doesn't exist
            ReturnValues="ALL_NEW",
        )
    except ClientError as exc:
        if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return not_found()
        logger.error(json.dumps({"action": "update_item", "error": str(exc)}))
        return error("Failed to update item")

    logger.info(json.dumps({"action": "update_item", "item_id": item_id, "status": "success"}))
    return success(result["Attributes"])
