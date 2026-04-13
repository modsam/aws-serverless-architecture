"""
GET /items — List all items (paginated scan).
For production use, prefer a GSI-backed Query over a full Scan.
"""

import json
import logging

from utils.db import table
from utils.response import success, error

logger = logging.getLogger()
logger.setLevel(logging.INFO)

MAX_ITEMS = 100


def handler(event: dict, context) -> dict:
    logger.info(json.dumps({
        "action": "list_items",
        "request_id": context.aws_request_id,
    }))

    # Optional pagination via query string: ?lastKey=<base64-encoded-key>
    params = event.get("queryStringParameters") or {}
    limit = min(int(params.get("limit", MAX_ITEMS)), MAX_ITEMS)

    scan_kwargs = {"Limit": limit}

    last_key = params.get("lastKey")
    if last_key:
        scan_kwargs["ExclusiveStartKey"] = {"id": last_key}

    try:
        result = table.scan(**scan_kwargs)
    except Exception as exc:
        logger.error(json.dumps({"action": "list_items", "error": str(exc)}))
        return error("Failed to list items")

    response_body = {
        "items": result.get("Items", []),
        "count": result.get("Count", 0),
    }

    # Include the next page key if there are more results
    if "LastEvaluatedKey" in result:
        response_body["nextKey"] = result["LastEvaluatedKey"].get("id")

    logger.info(json.dumps({"action": "list_items", "count": response_body["count"], "status": "success"}))
    return success(response_body)
