"""Tests for get_item Lambda handler."""

import json
import os
import pytest
from unittest.mock import MagicMock, patch

os.environ.setdefault("DYNAMODB_TABLE", "test-items")
os.environ.setdefault("AWS_REGION", "eu-west-2")
os.environ.setdefault("AWS_DEFAULT_REGION", "eu-west-2")


def make_context():
    ctx = MagicMock()
    ctx.aws_request_id = "test-req-002"
    return ctx


@patch("utils.db.table")
def test_get_item_success(mock_table):
    mock_table.get_item.return_value = {
        "Item": {"id": "abc-123", "name": "Test Item", "description": "Found"}
    }
    from src.handlers.get_item import handler

    event = {"pathParameters": {"id": "abc-123"}}
    response = handler(event, make_context())

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["id"] == "abc-123"


@patch("utils.db.table")
def test_get_item_not_found(mock_table):
    mock_table.get_item.return_value = {}
    from src.handlers.get_item import handler

    event = {"pathParameters": {"id": "does-not-exist"}}
    response = handler(event, make_context())

    assert response["statusCode"] == 404


@patch("utils.db.table")
def test_get_item_no_id(mock_table):
    from src.handlers.get_item import handler

    event = {"pathParameters": None}
    response = handler(event, make_context())

    assert response["statusCode"] == 404


@patch("utils.db.table")
def test_get_item_dynamodb_error(mock_table):
    mock_table.get_item.side_effect = Exception("Connection timeout")
    from src.handlers.get_item import handler

    event = {"pathParameters": {"id": "abc-123"}}
    response = handler(event, make_context())

    assert response["statusCode"] == 500
