
import pytest

from src.github_client import GitHubClient


def test_parse_valid_repository_url():
    owner, repo = GitHubClient.parse_repository_url(
        "https://github.com/pallets/flask"
    )

    assert owner == "pallets"
    assert repo == "flask"


def test_parse_repository_url_with_git_extension():
    owner, repo = GitHubClient.parse_repository_url(
        "https://github.com/pallets/flask.git"
    )

    assert owner == "pallets"
    assert repo == "flask"


def test_parse_repository_url_with_trailing_slash():
    owner, repo = GitHubClient.parse_repository_url(
        "https://github.com/pallets/flask/"
    )

    assert owner == "pallets"
    assert repo == "flask"


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/pallets/flask",
        "https://github.com/pallets",
        "https://github.com/pallets/flask/issues",
        "http://github.com/pallets/flask",
        "",
    ],
)
def test_invalid_repository_urls(url):
    with pytest.raises(ValueError):
        GitHubClient.parse_repository_url(url)

from unittest.mock import Mock

import pytest
import requests


@pytest.mark.parametrize(
    ("status_code", "expected_message"),
    [
        (404, "Repository not found or not public."),
        (401, "Invalid or expired GitHub token."),
        (403, "GitHub API rate limit or access restriction."),
        (500, "GitHub API error: 500"),
    ],
)
def test_get_repository_http_errors(status_code, expected_message):
    client = GitHubClient()

    response = Mock()
    response.status_code = status_code

    error = requests.exceptions.HTTPError(response=response)
    response.raise_for_status.side_effect = error

    client.session.get = Mock(return_value=response)

    expected_exception = (
        ValueError if status_code in (401, 404, 403)
        else RuntimeError
    )

    with pytest.raises(expected_exception, match=expected_message):
        client.get_repository("https://github.com/pallets/flask")


def test_get_repository_timeout():
    client = GitHubClient()

    client.session.get = Mock(
        side_effect=requests.exceptions.Timeout
    )

    with pytest.raises(
        RuntimeError,
        match="GitHub API request timed out.",
    ):
        client.get_repository("https://github.com/pallets/flask")


def test_get_repository_connection_error():
    client = GitHubClient()

    client.session.get = Mock(
        side_effect=requests.exceptions.ConnectionError
    )

    with pytest.raises(
        RuntimeError,
        match="Could not connect to GitHub",
    ):
        client.get_repository("https://github.com/pallets/flask")
