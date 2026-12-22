
from src.github_client import GitHubClient
from src.data_collection import collect_repository_data

from src.preprocessing import (
    process_commits,
    process_issues,
    process_pull_requests,
    process_contributors
)

from src.metrics import calculate_repository_metrics


def run_analysis(repository_url, per_page=100, max_pages=5):
    """Run the complete repository analysis pipeline."""

    client = GitHubClient()

    # Step 1: Collect repository data
    data = collect_repository_data(
        client,
        repository_url,
        per_page=per_page,
        max_pages=max_pages
    )

    # Step 2: Preprocess collected data
    commits = process_commits(data["commits"])
    issues = process_issues(data["issues"])
    prs = process_pull_requests(data["pull_requests"])
    contributors = process_contributors(data["contributors"])

    # Step 3: Calculate metrics
    metrics = calculate_repository_metrics(
        commits,
        issues,
        prs,
        contributors,
        data_scope=data["data_scope"]
    )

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
