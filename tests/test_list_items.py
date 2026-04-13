"""Tests for list_items Lambda handler."""

import json
import os
from unittest.mock import MagicMock, patch

os.environ.setdefault("DYNAMODB_TABLE", "test-items")
os.environ.setdefault("AWS_REGION", "eu-west-2")
os.environ.setdefault("AWS_DEFAULT_REGION", "eu-west-2")


def make_context():
    ctx = MagicMock()
    ctx.aws_request_id = "test-req-003"
    return ctx


@patch("utils.db.table")
def test_list_items_success(mock_table):
    mock_table.scan.return_value = {
        "Items": [
            {"id": "1", "name": "Item One"},
            {"id": "2", "name": "Item Two"},
        ],
        "Count": 2,
    }
    from src.handlers.list_items import handler

    response = handler({"queryStringParameters": None}, make_context())

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["count"] == 2
    assert len(body["items"]) == 2


@patch("utils.db.table")
def test_list_items_empty(mock_table):
    mock_table.scan.return_value = {"Items": [], "Count": 0}
    from src.handlers.list_items import handler

    response = handler({"queryStringParameters": None}, make_context())

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["count"] == 0


@patch("utils.db.table")
def test_list_items_pagination(mock_table):
    mock_table.scan.return_value = {
        "Items": [{"id": "1", "name": "Item One"}],
        "Count": 1,
        "LastEvaluatedKey": {"id": "1"},
    }
    from src.handlers.list_items import handler

    response = handler({"queryStringParameters": {"limit": "1"}}, make_context())

    body = json.loads(response["body"])
    assert "nextKey" in body
    assert body["nextKey"] == "1"


@patch("utils.db.table")
def test_list_items_dynamodb_error(mock_table):
    mock_table.scan.side_effect = Exception("Throttled")
    from src.handlers.list_items import handler

    response = handler({"queryStringParameters": None}, make_context())

    assert response["statusCode"] == 500
