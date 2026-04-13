"""Tests for create_item Lambda handler."""

import json
import os
import pytest
from unittest.mock import MagicMock, patch

os.environ.setdefault("DYNAMODB_TABLE", "test-items")
os.environ.setdefault("AWS_REGION", "eu-west-2")
os.environ.setdefault("AWS_DEFAULT_REGION", "eu-west-2")


def make_context(request_id="test-req-001"):
    ctx = MagicMock()
    ctx.aws_request_id = request_id
    return ctx


def make_event(body: dict | None = None):
    return {"body": json.dumps(body) if body else None, "pathParameters": None}


@patch("utils.db.table")
def test_create_item_success(mock_table):
    mock_table.put_item.return_value = {}
    from src.handlers.create_item import handler

    response = handler(make_event({"name": "Test Item", "description": "A test"}), make_context())

    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["name"] == "Test Item"
    assert "id" in body
    assert "createdAt" in body


@patch("utils.db.table")
def test_create_item_missing_name(mock_table):
    from src.handlers.create_item import handler

    response = handler(make_event({"description": "no name"}), make_context())

    assert response["statusCode"] == 400
    assert "name" in json.loads(response["body"])["error"]


@patch("utils.db.table")
def test_create_item_invalid_json(mock_table):
    from src.handlers.create_item import handler

    event = {"body": "not-json", "pathParameters": None}
    response = handler(event, make_context())

    assert response["statusCode"] == 400


@patch("utils.db.table")
def test_create_item_dynamodb_error(mock_table):
    mock_table.put_item.side_effect = Exception("DynamoDB unavailable")
    from src.handlers.create_item import handler

    response = handler(make_event({"name": "Test"}), make_context())

    assert response["statusCode"] == 500
