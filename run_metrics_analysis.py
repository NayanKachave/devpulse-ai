
from src.github_client import GitHubClient
from src.data_collection import collect_repository_data

from src.preprocessing import (
    process_commits,
    process_issues,
    process_pull_requests,
    process_contributors
)

from src.metrics import (
    calculate_repository_metrics,
    calculate_contributor_analytics,
    calculate_commit_analytics,
    calculate_issue_analytics,
    calculate_pr_analytics
)


def run_analysis(repository_url, per_page=100, max_pages=5):
    """Run the complete repository analysis pipeline."""

    client = GitHubClient()

    data = collect_repository_data(
        client,
        repository_url,
        per_page=per_page,
        max_pages=max_pages
    )

    # Preprocessing
    commits = process_commits(data["commits"])
    issues = process_issues(data["issues"])
    prs = process_pull_requests(data["pull_requests"])
    contributors = process_contributors(data["contributors"])

    # Repository metrics
    metrics = calculate_repository_metrics(
        commits,
        issues,
        prs,
        contributors,
        data_scope=data["data_scope"]
    )

    # Contributor analytics
    contributor_analytics = calculate_contributor_analytics(
        contributors
    )

    # Commit analytics
    commit_analytics = calculate_commit_analytics(
        commits
    )

    # Issue analytics
    issue_analytics = calculate_issue_analytics(
        issues
    )

    # Pull request analytics
    pr_analytics = calculate_pr_analytics(
        prs
    )

    # Combine all analytics
    metrics["contributor_analytics"] = contributor_analytics
    metrics["commit_analytics"] = commit_analytics
    metrics["issue_analytics"] = issue_analytics
    metrics["pr_analytics"] = pr_analytics

    return metrics


if __name__ == "__main__":

    repository_url = "https://github.com/pallets/flask"

    metrics = run_analysis(
        repository_url,
        per_page=100,
        max_pages=5
    )

    print("\nDEV PULSE AI - REPOSITORY HEALTH REPORT")
    print("=======================================")

    for name, value in metrics.items():
        print(f"{name.replace('_', ' ').title()}: {value}")
