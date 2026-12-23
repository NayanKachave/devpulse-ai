
import pandas as pd

from src.metrics import (
    calculate_commit_analytics,
    calculate_contributor_analytics,
    calculate_issue_analytics,
    calculate_pr_analytics,
    calculate_repository_metrics,
)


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
    assert result["health_score"] == 0


def test_health_score_is_between_zero_and_hundred():
    commits = pd.DataFrame({
        "author": ["Alice", "Bob"],
        "date": pd.to_datetime(
            ["2026-12-21", "2026-12-22"],
            utc=True
        )
    })

    issues = pd.DataFrame({
        "state": ["closed", "open"]
    })

    prs = pd.DataFrame({
        "state": ["closed", "open"],
        "merged_at": ["2026-12-21", None]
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

    assert 0 <= result["health_score"] <= 100


def test_health_score_components_are_returned():
    result = calculate_repository_metrics(
        pd.DataFrame(),
        pd.DataFrame(),
        pd.DataFrame(),
        pd.DataFrame()
    )

    assert result["activity_score"] == 0
    assert result["issue_score"] == 0
    assert result["pr_score"] == 0
    assert result["contributor_score"] == 0


def test_contributor_analytics():
    contributors = pd.DataFrame({
        "username": ["Alice", "Bob", "Charlie"],
        "contributions": [100, 50, 25],
        "profile_url": [
            "https://github.com/Alice",
            "https://github.com/Bob",
            "https://github.com/Charlie"
        ]
    })

    result = calculate_contributor_analytics(contributors)

    assert result["total_contributors"] == 3
    assert result["total_contributions"] == 175
    assert result["top_contributors"][0]["username"] == "Alice"
    assert result["top_contributors"][0]["contributions"] == 100


def test_empty_contributor_analytics():
    result = calculate_contributor_analytics(pd.DataFrame())

    assert result["total_contributors"] == 0
    assert result["total_contributions"] == 0
    assert result["top_contributors"] == []


def test_commit_analytics():
    commits = pd.DataFrame({
        "author": ["Alice", "Bob", "Alice", "Charlie"],
        "date": pd.to_datetime([
            "2026-10-10",
            "2026-10-15",
            "2026-11-05",
            "2026-11-20"
        ], utc=True)
    })

    result = calculate_commit_analytics(commits)

    assert result["total_commits_analyzed"] == 4
    assert len(result["monthly_activity"]) == 2

    assert result["monthly_activity"][0]["month"] == "2026-10"
    assert result["monthly_activity"][0]["commits"] == 2

    assert result["monthly_activity"][1]["month"] == "2026-11"
    assert result["monthly_activity"][1]["commits"] == 2

    assert result["top_commit_authors"][0]["author"] == "Alice"

    assert result["busiest_month"]["month"] == "2026-10"


def test_empty_commit_analytics():
    result = calculate_commit_analytics(pd.DataFrame())

    assert result["total_commits_analyzed"] == 0
    assert result["monthly_activity"] == []
    assert result["top_commit_authors"] == []
    assert result["busiest_month"] is None


def test_commit_analytics_with_invalid_dates():
    commits = pd.DataFrame({
        "author": ["Alice", "Bob"],
        "date": ["invalid-date", "2026-11-20"]
    })

    result = calculate_commit_analytics(commits)

    assert result["total_commits_analyzed"] == 1
    assert result["monthly_activity"][0]["month"] == "2026-11"
def test_issue_analytics():
    issues = pd.DataFrame({
        "state": ["closed", "open", "closed"],
        "created_at": pd.to_datetime([
            "2026-12-01", "2026-12-05", "2026-12-10"
        ], utc=True),
        "closed_at": pd.to_datetime([
            "2026-12-03", None, "2026-12-15"
        ], utc=True)
    })

    result = calculate_issue_analytics(issues)

    assert result["total_issues_analyzed"] == 3
    assert result["open_issues"] == 1
    assert result["closed_issues"] == 2
    assert result["average_resolution_days"] == 3.5


def test_pr_analytics():
    prs = pd.DataFrame({
        "state": ["closed", "open", "closed"],
        "created_at": pd.to_datetime([
            "2026-12-01", "2026-12-05", "2026-12-10"
        ], utc=True),
        "merged_at": pd.to_datetime([
            "2026-12-03", None, "2026-12-13"
        ], utc=True)
    })

    result = calculate_pr_analytics(prs)

    assert result["total_prs_analyzed"] == 3
    assert result["open_prs"] == 1
    assert result["closed_prs"] == 2
    assert result["merged_prs"] == 2
    assert result["average_merge_days"] == 2.5