import requests


def _fetch_list(client, endpoint, params=None, max_pages=5):
    """
    Fetch multiple pages of records from a GitHub API endpoint.
    """

    if max_pages < 1:
        raise ValueError("max_pages must be at least 1.")

    url = f"{client.BASE_URL}{endpoint}"

    request_params = (params or {}).copy()
    per_page = request_params.get("per_page", 100)

    all_records = []
    seen_records = set()

    for page in range(1, max_pages + 1):

        request_params["page"] = page

        try:
            response = client.session.get(
                url,
                params=request_params,
                timeout=15
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, list):
                raise RuntimeError("Unexpected GitHub API response.")

            # Stop when GitHub returns no more records.
            if not data:
                break

            for record in data:

                # Identify records using their unique GitHub identifier.
                record_id = (
                    record.get("sha")
                    or record.get("number")
                    or record.get("id")
                    or record.get("login")
                )

                if record_id is None:
                    all_records.append(record)

                elif record_id not in seen_records:
                    all_records.append(record)
                    seen_records.add(record_id)

            # Last page reached.
            if len(data) < per_page:
                break

        except requests.exceptions.HTTPError as error:
            status = error.response.status_code

            if status == 404:
                raise ValueError(
                    "Repository or API endpoint not found."
                ) from error

            if status == 403:
                raise RuntimeError(
                    "GitHub API rate limit or access restriction."
                ) from error

            raise RuntimeError(
                f"GitHub API returned status {status}."
            ) from error

        except requests.exceptions.Timeout as error:
            raise RuntimeError(
                "GitHub API request timed out."
            ) from error

        except requests.exceptions.RequestException as error:
            raise RuntimeError(
                f"GitHub API connection failed: {error}"
            ) from error

    return all_records


def collect_repository_data(
    client,
    repository_url,
    per_page=100,
    max_pages=5
):
    """
    Collect commits, issues, pull requests and contributors
    from a public GitHub repository using pagination.
    """

    if not 1 <= per_page <= 100:
        raise ValueError("per_page must be between 1 and 100.")

    if max_pages < 1:
        raise ValueError("max_pages must be at least 1.")

    owner, repo = client.parse_repository_url(repository_url)

    base_endpoint = f"/repos/{owner}/{repo}"

    commits = _fetch_list(
        client,
        f"{base_endpoint}/commits",
        {"per_page": per_page},
        max_pages
    )

    all_issues = _fetch_list(
        client,
        f"{base_endpoint}/issues",
        {"state": "all", "per_page": per_page},
        max_pages
    )

    # GitHub's Issues API also returns pull requests.
    issues = [
        issue for issue in all_issues
        if "pull_request" not in issue
    ]

    pull_requests = _fetch_list(
        client,
        f"{base_endpoint}/pulls",
        {"state": "all", "per_page": per_page},
        max_pages
    )

    contributors = _fetch_list(
        client,
        f"{base_endpoint}/contributors",
        {"per_page": per_page},
        max_pages
    )

    return {
        "repository": f"{owner}/{repo}",
        "commits": commits,
        "issues": issues,
        "pull_requests": pull_requests,
        "contributors": contributors,
        "data_scope": (
            f"Maximum {max_pages} pages per category, "
            f"up to {per_page} records per page"
        )
    }