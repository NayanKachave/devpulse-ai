
from src.github_client import GitHubClient
from src.data_collection import collect_repository_data


client = GitHubClient()

repository_url = "https://github.com/pallets/flask"

try:
    data = collect_repository_data(client, repository_url)

    print("\nDEV PULSE AI - DATA COLLECTION SUCCESSFUL")
    print("-----------------------------------------")
    print("Repository:", data["repository"])
    print("Commits collected:", len(data["commits"]))
    print("Issues collected:", len(data["issues"]))
    print("Pull requests collected:", len(data["pull_requests"]))
    print("Contributors collected:", len(data["contributors"]))

except (ValueError, RuntimeError) as error:
    print("Data collection failed:", error)
