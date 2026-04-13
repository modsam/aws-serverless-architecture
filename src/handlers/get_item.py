"""
GET /items/{id} — Retrieve a single item by ID.
"""

import json
import logging

from utils.db import table
from utils.response import success, not_found, error

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event: dict, context) -> dict:
    item_id = (event.get("pathParameters") or {}).get("id")

    logger.info(json.dumps({
        "action": "get_item",
        "item_id": item_id,
        "request_id": context.aws_request_id,
    }))

    if not item_id:
        return not_found()

    try:
        result = table.get_item(Key={"id": item_id})
    except Exception as exc:
        logger.error(json.dumps({"action": "get_item", "error": str(exc)}))
        return error("Failed to retrieve item")

    item = result.get("Item")
    if not item:
        return not_found()

    return success(item)
