
from src.data_collection import collect_repository_data
from src.github_client import GitHubClient
from src.preprocessing import (
    process_commits,
    process_contributors,
    process_issues,
    process_pull_requests,
)

client = GitHubClient()

url = "https://github.com/pallets/flask"

data = collect_repository_data(client, url)

commits_df = process_commits(data["commits"])
issues_df = process_issues(data["issues"])
prs_df = process_pull_requests(data["pull_requests"])
contributors_df = process_contributors(data["contributors"])

print("\nDEV PULSE AI - PREPROCESSING REPORT")
print("----------------------------------")

print("Commits:", commits_df.shape)
print("Issues:", issues_df.shape)
print("Pull Requests:", prs_df.shape)
print("Contributors:", contributors_df.shape)

print("\nRecent commit records:")
print(commits_df.head())

print("\nPreprocessing completed successfully!")
