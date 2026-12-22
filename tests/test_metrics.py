
import pandas as pd

from src.metrics import calculate_repository_metrics


def test_repository_metrics():
    commits = pd.DataFrame({
        "author": ["Alice", "Bob", "Alice"],
        "date": pd.to_datetime([
            "2026-12-20",
            "2026-12-21",
            "2026-12-22"
        ], utc=True)
    })

    issues = pd.DataFrame({
        "state": ["open", "closed", "open"]
    })

    prs = pd.DataFrame({
        "state": ["closed", "open", "closed"],
        "merged_at": [
            "2026-12-20",
            None,
            "2026-12-21"
        ]
    })

    contributors = pd.DataFrame({
        "username": ["Alice", "Bob"]
    })

    result = calculate_repository_metrics(
        commits,
        issues,
        prs,
        contributors
    )

    assert result["total_commits"] == 3
    assert result["unique_commit_authors"] == 2
    assert result["open_issues"] == 2
    assert result["closed_issues"] == 1
    assert result["merged_pull_requests"] == 2
    assert result["open_pull_requests"] == 1
    assert result["total_contributors"] == 2
    assert result["pull_request_merge_rate_percent"] == 66.67


def test_empty_dataframes():
    result = calculate_repository_metrics(
        pd.DataFrame(),
        pd.DataFrame(),
        pd.DataFrame(),
        pd.DataFrame()
    )

    assert result["total_commits"] == 0
    assert result["total_issues"] == 0
    assert result["total_pull_requests"] == 0
    assert result["total_contributors"] == 0
    assert result["pull_request_merge_rate_percent"] == 0.0
