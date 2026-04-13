"""
POST /items — Create a new item in DynamoDB.
"""

import json
import logging
import uuid
from datetime import datetime, timezone

from utils.db import table
from utils.response import created, bad_request, error

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event: dict, context) -> dict:
    logger.info(json.dumps({
        "action": "create_item",
        "request_id": context.aws_request_id,
    }))

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return bad_request("Request body must be valid JSON")

    name = body.get("name", "").strip()
    if not name:
        return bad_request("'name' is required")

    item = {
        "id": str(uuid.uuid4()),
        "name": name,
        "description": body.get("description", ""),
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": datetime.now(timezone.utc).isoformat(),
    }

    try:
        table.put_item(Item=item)
    except Exception as exc:
        logger.error(json.dumps({"action": "create_item", "error": str(exc)}))
        return error("Failed to create item")

    logger.info(json.dumps({"action": "create_item", "item_id": item["id"], "status": "success"}))
    return created(item)
