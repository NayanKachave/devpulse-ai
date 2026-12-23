
import os
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

load_dotenv()


class GitHubClient:
    """Client for fetching public GitHub repository information."""

    BASE_URL = "https://api.github.com"

    def __init__(self):
        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "User-Agent": "DevPulse-AI"
        })

        github_token = os.getenv("GITHUB_TOKEN")

        if github_token:
            self.session.headers.update({
                "Authorization": f"Bearer {github_token}"
            })

    @staticmethod
    def parse_repository_url(repository_url):
        """Extract owner and repository name from a valid GitHub URL."""

        if not isinstance(repository_url, str) or not repository_url.strip():
            raise ValueError("Please enter a valid GitHub repository URL.")

        parsed_url = urlparse(repository_url.strip())

        if (
            parsed_url.scheme != "https"
            or parsed_url.netloc.lower() not in {
                "github.com",
                "www.github.com"
            }
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise ValueError("Please enter a valid GitHub repository URL.")

        parts = parsed_url.path.strip("/").split("/")

        if len(parts) != 2 or not all(parts):
            raise ValueError(
                "URL must contain only the owner and repository name."
            )

        owner = parts[0]
        repository = parts[1].removesuffix(".git")

        if not owner or not repository:
            raise ValueError("Repository owner or name is missing.")

        return owner, repository

    def get_repository(self, repository_url):
        """Fetch repository details using the GitHub REST API."""

        owner, repository = self.parse_repository_url(repository_url)

        endpoint = f"{self.BASE_URL}/repos/{owner}/{repository}"

        try:
            response = self.session.get(endpoint, timeout=15)
            response.raise_for_status()

            return response.json()

        except requests.exceptions.HTTPError as error:
            status = error.response.status_code

            if status == 404:
                raise ValueError(
                    "Repository not found or not public."
                ) from error

            if status == 401:
                raise ValueError(
                    "Invalid or expired GitHub token."
                ) from error

            if status == 403:
                remaining = response.headers.get(
                    "X-RateLimit-Remaining"
                )

                reset_time = response.headers.get(
                    "X-RateLimit-Reset"
                )

                if remaining == "0":
                    message = "GitHub API rate limit exceeded."

                    if reset_time:
                        message += (
                            f" Rate limit resets at Unix timestamp "
                            f"{reset_time}."
                        )

                    raise ValueError(message) from error

                raise ValueError(
                    "GitHub API access forbidden. "
                    "Check repository permissions or secondary rate limits."
                ) from error


            raise RuntimeError(
                f"GitHub API error: {status}"
            ) from error

        except requests.exceptions.Timeout as error:
            raise RuntimeError(
                "GitHub API request timed out."
            ) from error

        except requests.exceptions.RequestException as error:
            raise RuntimeError(
                f"Could not connect to GitHub: {error}"
            ) from error
