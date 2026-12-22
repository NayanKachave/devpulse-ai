
from unittest.mock import Mock

from src.data_collection import _fetch_list


def create_response(data):
    """Create a fake GitHub API response."""

    response = Mock()
    response.json.return_value = data
    response.raise_for_status.return_value = None

    return response


def create_client(responses):
    """Create a fake GitHub client."""

    client = Mock()
    client.BASE_URL = "https://api.github.com"
    client.session.get.side_effect = responses

    return client


def test_fetch_multiple_pages():
    """Verify that records are collected from multiple pages."""

    client = create_client([
        create_response([
            {"sha": "abc"},
            {"sha": "def"}
        ]),
        create_response([
            {"sha": "ghi"}
        ])
    ])

    records = _fetch_list(
        client,
        "/repos/test/project/commits",
        {"per_page": 2},
        max_pages=5
    )

    assert len(records) == 3
    assert client.session.get.call_count == 2


def test_fetch_removes_duplicate_records():
    """Verify that duplicate records are not added."""

    client = create_client([
        create_response([
            {"sha": "abc"},
            {"sha": "def"}
        ]),
        create_response([
            {"sha": "abc"},
            {"sha": "ghi"}
        ])
    ])

    records = _fetch_list(
        client,
        "/repos/test/project/commits",
        {"per_page": 2},
        max_pages=2
    )

    assert len(records) == 3


def test_fetch_stops_at_max_pages():
    """Verify that fetching respects the maximum page limit."""

    client = create_client([
        create_response([{"sha": "abc"}, {"sha": "def"}]),
        create_response([{"sha": "ghi"}, {"sha": "jkl"}])
    ])

    records = _fetch_list(
        client,
        "/repos/test/project/commits",
        {"per_page": 2},
        max_pages=2
    )

    assert len(records) == 4
    assert client.session.get.call_count == 2
