
from src.github_client import GitHubClient

client = GitHubClient()

repository_url = "https://github.com/pallets/flask"

try:
    repository = client.get_repository(repository_url)

    print("\nDEV PULSE AI - GITHUB CONNECTION SUCCESSFUL")
    print("------------------------------------------")
    print("Repository:", repository["full_name"])
    print("Description:", repository["description"])
    print("Stars:", repository["stargazers_count"])
    print("Forks:", repository["forks_count"])
    print("Open Issues:", repository["open_issues_count"])

except (ValueError, RuntimeError) as error:
    print("Error:", error)
