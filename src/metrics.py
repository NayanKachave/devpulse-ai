
import pandas as pd
from datetime import datetime, timezone


def calculate_repository_metrics(
    commits_df,
    issues_df,
    prs_df,
    contributors_df,
    data_scope="Collected sample; completeness not verified"
):
    """Calculate repository metrics and an experimental health score."""

    total_commits = len(commits_df)
    total_issues = len(issues_df)
    total_prs = len(prs_df)
    total_contributors = len(contributors_df)

    # Commit analysis
    unique_commit_authors = 0
    latest_commit_date = None

    if not commits_df.empty:
        unique_commit_authors = (
            commits_df["author"].dropna().nunique()
        )

        if "date" in commits_df.columns:
            valid_dates = commits_df["date"].dropna()

            if not valid_dates.empty:
                latest_commit_date = valid_dates.max().isoformat()

    # Issue analysis
    open_issues = 0
    closed_issues = 0

    if not issues_df.empty:
        open_issues = int(
            (issues_df["state"] == "open").sum()
        )

        closed_issues = int(
            (issues_df["state"] == "closed").sum()
        )

    # Pull request analysis
    open_prs = 0
    closed_prs = 0
    merged_prs = 0

    if not prs_df.empty:
        open_prs = int(
            (prs_df["state"] == "open").sum()
        )

        closed_prs = int(
            (prs_df["state"] == "closed").sum()
        )

        merged_prs = int(
            prs_df["merged_at"].notna().sum()
        )

    merge_rate = (
        round((merged_prs / total_prs) * 100, 2)
        if total_prs > 0 else 0.0
    )

    # Repository health score components

    # 1. Recent commit activity: maximum 30 points
    activity_score = 0

    if latest_commit_date:
        latest_date = datetime.fromisoformat(
            latest_commit_date.replace("Z", "+00:00")
        )

        if latest_date.tzinfo is None:
            latest_date = latest_date.replace(
                tzinfo=timezone.utc
            )

        days_since_commit = max(
            0,
            (datetime.now(timezone.utc) - latest_date).days
        )

        if days_since_commit <= 7:
            activity_score = 30
        elif days_since_commit <= 30:
            activity_score = 24
        elif days_since_commit <= 90:
            activity_score = 15
        elif days_since_commit <= 180:
            activity_score = 7

    # 2. Issue closure ratio: maximum 25 points
    issue_score = (
        (closed_issues / total_issues) * 25
        if total_issues > 0 else 0
    )

    # 3. Pull request merge ratio: maximum 25 points
    pr_score = (
        (merged_prs / total_prs) * 25
        if total_prs > 0 else 0
    )

    # 4. Contributor diversity: maximum 20 points
    contributor_score = min(
        unique_commit_authors / 10, 1
    ) * 20

    health_score = round(
        activity_score
        + issue_score
        + pr_score
        + contributor_score
    )

    return {
        "total_commits": total_commits,
        "unique_commit_authors": unique_commit_authors,
        "latest_commit_date": latest_commit_date,
        "total_issues": total_issues,
        "open_issues": open_issues,
        "closed_issues": closed_issues,
        "total_pull_requests": total_prs,
        "open_pull_requests": open_prs,
        "closed_pull_requests": closed_prs,
        "merged_pull_requests": merged_prs,
        "pull_request_merge_rate_percent": merge_rate,
        "total_contributors": total_contributors,
        "health_score": health_score,
        "activity_score": round(activity_score, 2),
        "issue_score": round(issue_score, 2),
        "pr_score": round(pr_score, 2),
        "contributor_score": round(contributor_score, 2),
        "data_scope": data_scope
    }


def calculate_contributor_analytics(contributors_df):
    """Calculate contributor rankings and contribution distribution."""

    if contributors_df.empty:
        return {
            "total_contributors": 0,
            "total_contributions": 0,
            "top_contributors": [],
            "contribution_share_percent": []
        }

    df = contributors_df.copy()

    df["contributions"] = pd.to_numeric(
        df["contributions"],
        errors="coerce"
    ).fillna(0)

    df = df[df["contributions"] >= 0]

    df = df.sort_values(
        by="contributions",
        ascending=False
    ).reset_index(drop=True)

    total_contributions = int(df["contributions"].sum())

    top_contributors = df.head(10).to_dict("records")

    contribution_share = []

    for _, row in df.head(10).iterrows():

        percentage = (
            round(
                (row["contributions"] / total_contributions) * 100,
                2
            )
            if total_contributions > 0 else 0
        )

        contribution_share.append({
            "username": row["username"],
            "contributions": int(row["contributions"]),
            "percentage": percentage,
            "profile_url": row["profile_url"]
        })

    return {
        "total_contributors": len(df),
        "total_contributions": total_contributions,
        "top_contributors": top_contributors,
        "contribution_share_percent": contribution_share
    }

def calculate_commit_analytics(commits_df):
    """Calculate monthly commit activity and active commit authors."""

    if commits_df.empty:
        return {
            "total_commits_analyzed": 0,
            "monthly_activity": [],
            "top_commit_authors": [],
            "busiest_month": None
        }

    df = commits_df.copy()

    # Validate and clean commit dates
    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce",
        utc=True
    )

    df = df.dropna(subset=["date"])

    if df.empty:
        return {
            "total_commits_analyzed": 0,
            "monthly_activity": [],
            "top_commit_authors": [],
            "busiest_month": None
        }

    # Monthly commit activity
    df["month"] = df["date"].dt.strftime("%Y-%m")

    monthly_counts = (
        df.groupby("month")
        .size()
        .reset_index(name="commits")
        .sort_values("month")
    )

    monthly_activity = monthly_counts.to_dict("records")

    # Most active commit authors
    if "author" in df.columns:

        df["author"] = df["author"].fillna("Unknown")

        author_counts = (
            df.groupby("author")
            .size()
            .reset_index(name="commits")
            .sort_values(
                "commits",
                ascending=False
            )
            .head(10)
        )

        top_commit_authors = author_counts.to_dict("records")

    else:
        top_commit_authors = []

    # Busiest month
    busiest_month = None

    if not monthly_counts.empty:
        busiest_row = monthly_counts.loc[
            monthly_counts["commits"].idxmax()
        ]

        busiest_month = {
            "month": busiest_row["month"],
            "commits": int(busiest_row["commits"])
        }

    return {
        "total_commits_analyzed": len(df),
        "monthly_activity": monthly_activity,
        "top_commit_authors": top_commit_authors,
        "busiest_month": busiest_month
    }
def calculate_issue_analytics(issues_df):
    """Analyze issue resolution time and monthly issue activity."""

    if issues_df.empty:
        return {
            "total_issues_analyzed": 0,
            "open_issues": 0,
            "closed_issues": 0,
            "average_resolution_days": None,
            "monthly_activity": []
        }

    df = issues_df.copy()

    df["created_at"] = pd.to_datetime(
        df["created_at"], errors="coerce", utc=True
    )

    df["closed_at"] = pd.to_datetime(
        df["closed_at"], errors="coerce", utc=True
    )

    df = df.dropna(subset=["created_at"])

    open_issues = int((df["state"] == "open").sum())
    closed_issues = int((df["state"] == "closed").sum())

    resolved = df.dropna(subset=["closed_at"]).copy()

    resolution_days = (
        (resolved["closed_at"] - resolved["created_at"])
        .dt.total_seconds() / 86400
    )

    resolution_days = resolution_days[resolution_days >= 0]

    average_resolution_days = (
        round(float(resolution_days.mean()), 2)
        if not resolution_days.empty else None
    )

    df["month"] = df["created_at"].dt.strftime("%Y-%m")

    monthly_activity = (
        df.groupby("month")
        .size()
        .reset_index(name="issues")
        .sort_values("month")
        .to_dict("records")
    )

    return {
        "total_issues_analyzed": len(df),
        "open_issues": open_issues,
        "closed_issues": closed_issues,
        "average_resolution_days": average_resolution_days,
        "monthly_activity": monthly_activity
    }


def calculate_pr_analytics(prs_df):
    """Analyze pull request merge time and monthly activity."""

    if prs_df.empty:
        return {
            "total_prs_analyzed": 0,
            "open_prs": 0,
            "closed_prs": 0,
            "merged_prs": 0,
            "average_merge_days": None,
            "monthly_activity": []
        }

    df = prs_df.copy()

    df["created_at"] = pd.to_datetime(
        df["created_at"], errors="coerce", utc=True
    )

    df["merged_at"] = pd.to_datetime(
        df["merged_at"], errors="coerce", utc=True
    )

    df = df.dropna(subset=["created_at"])

    open_prs = int((df["state"] == "open").sum())
    closed_prs = int((df["state"] == "closed").sum())
    merged_prs = int(df["merged_at"].notna().sum())

    merged = df.dropna(subset=["merged_at"]).copy()

    merge_days = (
        (merged["merged_at"] - merged["created_at"])
        .dt.total_seconds() / 86400
    )

    merge_days = merge_days[merge_days >= 0]

    average_merge_days = (
        round(float(merge_days.mean()), 2)
        if not merge_days.empty else None
    )

    df["month"] = df["created_at"].dt.strftime("%Y-%m")

    monthly_activity = (
        df.groupby("month")
        .size()
        .reset_index(name="pull_requests")
        .sort_values("month")
        .to_dict("records")
    )

    return {
        "total_prs_analyzed": len(df),
        "open_prs": open_prs,
        "closed_prs": closed_prs,
        "merged_prs": merged_prs,
        "average_merge_days": average_merge_days,
        "monthly_activity": monthly_activity
    }