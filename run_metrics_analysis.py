
from src.github_client import GitHubClient
from src.data_collection import collect_repository_data

from src.preprocessing import (
    process_commits,
    process_issues,
    process_pull_requests,
    process_contributors
)

from src.metrics import calculate_repository_metrics


client = GitHubClient()

url = "https://github.com/pallets/flask"

data = collect_repository_data(client, url)

commits = process_commits(data["commits"])
issues = process_issues(data["issues"])
prs = process_pull_requests(data["pull_requests"])
contributors = process_contributors(data["contributors"])

metrics = calculate_repository_metrics(
    commits,
    issues,
    prs,
    contributors
)

print("\nDEV PULSE AI - REPOSITORY HEALTH REPORT")
print("=======================================")

for name, value in metrics.items():
    print(f"{name.replace('_', ' ').title()}: {value}")
