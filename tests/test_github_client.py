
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
