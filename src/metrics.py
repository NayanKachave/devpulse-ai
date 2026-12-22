

def calculate_repository_metrics(
    commits_df,
    issues_df,
    prs_df,
    contributors_df,
    data_scope="Collected sample; completeness not verified"
):
    """Calculate repository health indicators from processed data."""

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
        "data_scope": data_scope
    }
