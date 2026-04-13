"""
Shared API Gateway response builder.
All Lambda handlers use these helpers to ensure consistent
response format, CORS headers, and HTTP status codes.
"""

import json
from typing import Any


CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
    "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
}


def success(body: Any, status_code: int = 200) -> dict:
    return {
        "statusCode": status_code,
        "headers": {**CORS_HEADERS, "Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def created(body: Any) -> dict:
    return success(body, status_code=201)


def no_content() -> dict:
    return {
        "statusCode": 204,
        "headers": CORS_HEADERS,
        "body": "",
    }


def error(message: str, status_code: int = 500) -> dict:
    return {
        "statusCode": status_code,
        "headers": {**CORS_HEADERS, "Content-Type": "application/json"},
        "body": json.dumps({"error": message}),
    }


def not_found(resource: str = "Item") -> dict:
    return error(f"{resource} not found", status_code=404)


def bad_request(message: str = "Invalid request body") -> dict:
    return error(message, status_code=400)
