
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
