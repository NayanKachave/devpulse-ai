
import requests


def _fetch_list(client, endpoint, params=None):
    """Fetch a list of records from a GitHub API endpoint."""

    url = f"{client.BASE_URL}{endpoint}"

    try:
        response = client.session.get(
            url,
            params=params,
            timeout=15
        )
        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise RuntimeError("Unexpected GitHub API response.")

        return data

    except requests.exceptions.HTTPError as error:
        status = error.response.status_code

        if status == 404:
            raise ValueError("Repository or API endpoint not found.") from error

        if status == 403:
            raise RuntimeError(
                "GitHub API rate limit or access restriction."
            ) from error

        raise RuntimeError(
            f"GitHub API returned status {status}."
        ) from error

    except requests.exceptions.Timeout as error:
        raise RuntimeError("GitHub API request timed out.") from error

    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"GitHub API connection failed: {error}") from error


def collect_repository_data(client, repository_url, per_page=100):
    """
    Collect commits, issues, pull requests and contributors
    from a public GitHub repository.
    """

    if not 1 <= per_page <= 100:
        raise ValueError("per_page must be between 1 and 100.")

    owner, repo = client.parse_repository_url(repository_url)

    base_endpoint = f"/repos/{owner}/{repo}"

    commits = _fetch_list(
        client,
        f"{base_endpoint}/commits",
        {"per_page": per_page}
    )

    all_issues = _fetch_list(
        client,
        f"{base_endpoint}/issues",
        {"state": "all", "per_page": per_page}
    )

    # GitHub's Issues API also returns pull requests.
    issues = [
        issue for issue in all_issues
        if "pull_request" not in issue
    ]

    pull_requests = _fetch_list(
        client,
        f"{base_endpoint}/pulls",
        {"state": "all", "per_page": per_page}
    )

    contributors = _fetch_list(
        client,
        f"{base_endpoint}/contributors",
        {"per_page": per_page}
    )

    return {
        "repository": f"{owner}/{repo}",
        "commits": commits,
        "issues": issues,
        "pull_requests": pull_requests,
        "contributors": contributors
    }
