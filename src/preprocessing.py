
import pandas as pd


def process_commits(commits):
    """Convert raw commit data into a clean DataFrame."""

    records = []

    for commit in commits:
        details = commit.get("commit", {})
        author = details.get("author", {})

        records.append({
            "sha": commit.get("sha"),
            "author": author.get("name"),
            "date": author.get("date"),
            "message": details.get("message"),
            "url": commit.get("html_url")
        })

    df = pd.DataFrame(records)

    if not df.empty:
        df["date"] = pd.to_datetime(
            df["date"], errors="coerce", utc=True
        )

        df = df.dropna(subset=["sha", "date"])
        df = df.drop_duplicates(subset=["sha"])

    return df


def process_issues(issues):
    """Convert GitHub issues into a clean DataFrame."""

    records = []

    for issue in issues:
        records.append({
            "number": issue.get("number"),
            "title": issue.get("title"),
            "state": issue.get("state"),
            "created_at": issue.get("created_at"),
            "updated_at": issue.get("updated_at"),
            "closed_at": issue.get("closed_at"),
            "author": (issue.get("user") or {}).get("login")
        })

    df = pd.DataFrame(records)

    if not df.empty:
        for column in ["created_at", "updated_at", "closed_at"]:
            df[column] = pd.to_datetime(
                df[column], errors="coerce", utc=True
            )

        df = df.dropna(subset=["number"])
        df = df.drop_duplicates(subset=["number"])

    return df


def process_pull_requests(pull_requests):
    """Convert pull request data into a clean DataFrame."""

    records = []

    for pr in pull_requests:
        records.append({
            "number": pr.get("number"),
            "title": pr.get("title"),
            "state": pr.get("state"),
            "created_at": pr.get("created_at"),
            "merged_at": pr.get("merged_at"),
            "author": (pr.get("user") or {}).get("login")
        })

    df = pd.DataFrame(records)

    if not df.empty:
        for column in ["created_at", "merged_at"]:
            df[column] = pd.to_datetime(
                df[column], errors="coerce", utc=True
            )

        df = df.dropna(subset=["number"])
        df = df.drop_duplicates(subset=["number"])

    return df


def process_contributors(contributors):
    """Convert contributor data into a clean DataFrame."""

    records = []

    for contributor in contributors:
        records.append({
            "username": contributor.get("login"),
            "contributions": contributor.get("contributions"),
            "profile_url": contributor.get("html_url")
        })

    df = pd.DataFrame(records)

    if not df.empty:
        df = df.dropna(subset=["username"])
        df = df.drop_duplicates(subset=["username"])

    return df
