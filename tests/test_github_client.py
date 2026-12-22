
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


def test_invalid_github_url():
    try:
        GitHubClient.parse_repository_url(
            "https://example.com/pallets/flask"
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_incomplete_repository_url():
    try:
        GitHubClient.parse_repository_url(
            "https://github.com/pallets"
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass
