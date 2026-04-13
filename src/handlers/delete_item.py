"""
DELETE /items/{id} — Delete an item by ID.
Returns 404 if the item does not exist (conditional delete).
"""

import json
import logging

from boto3.dynamodb.conditions import Attr
from botocore.exceptions import ClientError

from utils.db import table
from utils.response import no_content, not_found, error

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event: dict, context) -> dict:
    item_id = (event.get("pathParameters") or {}).get("id")

    logger.info(json.dumps({
        "action": "delete_item",
        "item_id": item_id,
        "request_id": context.aws_request_id,
    }))

    if not item_id:
        return not_found()

    try:
        table.delete_item(
            Key={"id": item_id},
            ConditionExpression=Attr("id").exists(),  # fail silently if already gone
        )
    except ClientError as exc:
        if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return not_found()
        logger.error(json.dumps({"action": "delete_item", "error": str(exc)}))
        return error("Failed to delete item")

    logger.info(json.dumps({"action": "delete_item", "item_id": item_id, "status": "success"}))
    return no_content()
