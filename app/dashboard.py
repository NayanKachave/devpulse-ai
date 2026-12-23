
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from run_metrics_analysis import run_analysis

st.set_page_config(
    page_title="DevPulse AI",
    page_icon="📊",
    layout="wide"
)

st.title("🚀 DevPulse AI")
st.subheader("GitHub Repository Intelligence & Health Analytics")

st.markdown("---")


# ==========================================
# SINGLE REPOSITORY ANALYSIS
# ==========================================

st.header("🔍 Analyze a GitHub Repository")

repository_url = st.text_input(
    "GitHub Repository URL",
    placeholder="https://github.com/pallets/flask",
    key="single_repo_url"
)

if st.button("Analyze Repository", type="primary"):

    if not repository_url.strip():
        st.warning("Please enter a GitHub repository URL.")

    else:
        try:
            with st.spinner("Analyzing repository... Please wait."):

                metrics = run_analysis(
                    repository_url.strip(),
                    per_page=100,
                    max_pages=5
                )

            st.session_state["metrics"] = metrics
            st.session_state["repository_url"] = repository_url.strip()

            st.success("Repository analysis completed!")

        except Exception as error:  # noqa: BLE001
            st.error(f"Analysis failed: {error}")


# ==========================================
# SINGLE REPOSITORY REPORT
# ==========================================

if "metrics" in st.session_state:

    metrics = st.session_state["metrics"]

    st.markdown("---")
    st.header("📊 Repository Health Report")

    st.caption(
        f'Repository: {st.session_state.get("repository_url", "")}'
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Commits", metrics["total_commits"])
    col2.metric("Total Issues", metrics["total_issues"])
    col3.metric("Pull Requests", metrics["total_pull_requests"])
    col4.metric("Contributors", metrics["total_contributors"])

    st.markdown("---")

    # ==========================================
    # REPOSITORY ACTIVITY
    # ==========================================

    st.subheader("Repository Activity")

    activity_data = {
        "Category": ["Commits", "Issues", "Pull Requests"],
        "Count": [
            metrics["total_commits"],
            metrics["total_issues"],
            metrics["total_pull_requests"]
        ]
    }

    fig = px.bar(
        activity_data,
        x="Category",
        y="Count",
        color="Category",
        title="Repository Activity Overview"
    )

    st.plotly_chart(fig, use_container_width=True)

    # ==========================================
    # PULL REQUEST ANALYSIS
    # ==========================================

    st.subheader("Pull Request Analysis")

    col1, col2, col3 = st.columns(3)

    col1.metric("Open PRs", metrics["open_pull_requests"])
    col2.metric("Closed PRs", metrics["closed_pull_requests"])
    col3.metric(
        "Merge Rate",
        f'{metrics["pull_request_merge_rate_percent"]}%'
    )

    st.caption(f'Data scope: {metrics["data_scope"]}')

    st.markdown("---")

    # ==========================================
    # HEALTH SCORE
    # ==========================================

    st.subheader("🏥 Repository Health Score")

    score = metrics["health_score"]

    gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={"text": "Experimental Health Score"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "#2563eb"},
            "steps": [
                {"range": [0, 40], "color": "#fee2e2"},
                {"range": [40, 70], "color": "#fef3c7"},
                {"range": [70, 100], "color": "#dcfce7"}
            ]
        }
    ))

    st.plotly_chart(gauge, use_container_width=True)

    st.caption(
        "Experimental heuristic based on collected data, "
        "not an official GitHub rating."
    )

    st.subheader("Health Score Breakdown")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Activity", f'{metrics["activity_score"]}/30')
    col2.metric("Issues", f'{metrics["issue_score"]}/25')
    col3.metric("Pull Requests", f'{metrics["pr_score"]}/25')
    col4.metric("Contributors", f'{metrics["contributor_score"]}/20')

    st.markdown("---")

    # ==========================================
    # CONTRIBUTOR ANALYTICS
    # ==========================================

    st.header("👥 Contributor Analytics")

    analytics = metrics.get("contributor_analytics", {})

    top_contributors = analytics.get("top_contributors", [])

    contribution_data = analytics.get(
        "contribution_share_percent", []
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Contributors",
        analytics.get("total_contributors", 0)
    )

    col2.metric(
        "Total Contributions",
        analytics.get("total_contributions", 0)
    )

    st.caption(
        "Contribution counts are based on GitHub's contributor "
        "endpoint and are commit-oriented. They may not represent "
        "all forms of engineering activity."
    )

    if top_contributors:

        st.subheader("🏆 Top 10 Contributors")

        contributor_chart_data = [
            {
                "Username": contributor["username"],
                "Contributions": contributor["contributions"]
            }
            for contributor in top_contributors
        ]

        fig_contributors = px.bar(
            contributor_chart_data,
            x="Contributions",
            y="Username",
            orientation="h",
            title="Top Contributors by Contribution Count",
            text="Contributions"
        )

        fig_contributors.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            fig_contributors,
            use_container_width=True
        )

        # Contribution Distribution

        st.subheader("📈 Contribution Distribution")

        distribution_data = [
            {
                "Username": contributor["username"],
                "Share (%)": contributor["percentage"]
            }
            for contributor in contribution_data
        ]

        fig_distribution = px.bar(
            distribution_data,
            x="Username",
            y="Share (%)",
            title="Top 10 Contributors' Share of Collected Contributions",
            text="Share (%)"
        )

        st.plotly_chart(
            fig_distribution,
            use_container_width=True
        )

        # Contributor Leaderboard

        st.subheader("Contributor Leaderboard")

        leaderboard = []

        for rank, contributor in enumerate(
            contribution_data, start=1
        ):
            leaderboard.append({
                "Rank": rank,
                "Username": contributor["username"],
                "Contributions": contributor["contributions"],
                "Share (%)": contributor["percentage"],
                "GitHub Profile": contributor["profile_url"]
            })

        st.dataframe(
            leaderboard,
            use_container_width=True,
            hide_index=True,
            column_config={
                "GitHub Profile": st.column_config.LinkColumn(
                    "GitHub Profile",
                    display_text="Open Profile"
                )
            }
        )

    else:
        st.info("No contributor analytics available for this repository.")

    # ==========================================
    # COMMIT ANALYTICS
    # ==========================================

    st.markdown("---")
    st.header("📈 Commit Analytics")

    commit_analytics = metrics.get("commit_analytics", {})

    monthly_activity = commit_analytics.get(
        "monthly_activity", []
    )

    top_commit_authors = commit_analytics.get(
        "top_commit_authors", []
    )

    busiest_month = commit_analytics.get("busiest_month")

    col1, col2 = st.columns(2)

    col1.metric(
        "Commits Analyzed",
        commit_analytics.get("total_commits_analyzed", 0)
    )

    if busiest_month:

        col2.metric(
            "Busiest Month",
            busiest_month["month"],
            f'{busiest_month["commits"]} commits'
        )

    else:
        col2.metric("Busiest Month", "N/A")

    st.caption(
        "Commit analytics are calculated from the collected "
        "commit sample, subject to the configured pagination limits. "
        "They do not necessarily represent the complete repository history."
    )

    # Monthly Commit Activity

    if monthly_activity:

        st.subheader("Monthly Commit Activity")

        monthly_chart = px.line(
            monthly_activity,
            x="month",
            y="commits",
            markers=True,
            title="Commit Activity Over Time",
            labels={
                "month": "Month",
                "commits": "Number of Commits"
            }
        )

        monthly_chart.update_layout(
            xaxis_title="Month",
            yaxis_title="Commits",
            hovermode="x unified"
        )

        st.plotly_chart(
            monthly_chart,
            use_container_width=True
        )

    else:
        st.info("No monthly commit activity available.")

    # Top Commit Authors

    if top_commit_authors:

        st.subheader("🏆 Top 10 Commit Authors")

        author_chart = px.bar(
            top_commit_authors,
            x="commits",
            y="author",
            orientation="h",
            text="commits",
            title="Most Active Commit Authors",
            labels={
                "author": "Author",
                "commits": "Commits"
            }
        )

        author_chart.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            author_chart,
            use_container_width=True
        )

    else:
        st.info("No commit author analytics available.")


    # ==========================================
    # ISSUE INTELLIGENCE
    # ==========================================

    st.markdown("---")
    st.header("🐛 Issue Intelligence")

    issue_analytics = metrics.get("issue_analytics", {})

    issue_monthly = issue_analytics.get(
        "monthly_activity", []
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Issues Analyzed",
        issue_analytics.get("total_issues_analyzed", 0)
    )

    col2.metric(
        "Open Issues",
        issue_analytics.get("open_issues", 0)
    )

    col3.metric(
        "Closed Issues",
        issue_analytics.get("closed_issues", 0)
    )

    resolution_days = issue_analytics.get(
        "average_resolution_days"
    )

    if resolution_days is not None:
        st.metric(
            "Average Issue Resolution Time",
            f"{resolution_days} days"
        )
    else:
        st.metric(
            "Average Issue Resolution Time",
            "N/A"
        )

    st.caption(
        "Resolution time is calculated from collected issues "
        "with valid creation and closure dates. Results are "
        "limited by the configured collection scope."
    )

    if issue_monthly:

        st.subheader("📈 Monthly Issue Activity")

        issue_chart = px.line(
            issue_monthly,
            x="month",
            y="issues",
            markers=True,
            title="Monthly Issue Creation Trend",
            labels={
                "month": "Month",
                "issues": "Issues Created"
            }
        )

        issue_chart.update_layout(
            hovermode="x unified"
        )

        st.plotly_chart(
            issue_chart,
            use_container_width=True
        )

    else:
        st.info("No monthly issue activity available.")

    # ==========================================
    # PULL REQUEST INTELLIGENCE
    # ==========================================

    st.markdown("---")
    st.header("🔀 Pull Request Intelligence")

    pr_analytics = metrics.get("pr_analytics", {})

    pr_monthly = pr_analytics.get(
        "monthly_activity", []
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "PRs Analyzed",
        pr_analytics.get("total_prs_analyzed", 0)
    )

    col2.metric(
        "Open PRs",
        pr_analytics.get("open_prs", 0)
    )

    col3.metric(
        "Closed PRs",
        pr_analytics.get("closed_prs", 0)
    )

    col4.metric(
        "Merged PRs",
        pr_analytics.get("merged_prs", 0)
    )

    merge_days = pr_analytics.get(
        "average_merge_days"
    )

    if merge_days is not None:
        st.metric(
            "Average PR Merge Time",
            f"{merge_days} days"
        )
    else:
        st.metric(
            "Average PR Merge Time",
            "N/A"
        )

    st.caption(
        "Merged PRs are included in closed PRs. "
        "Merge time is calculated only for collected PRs "
        "with valid creation and merge dates."
    )

    if pr_monthly:

        st.subheader("📊 Monthly Pull Request Activity")

        pr_chart = px.bar(
            pr_monthly,
            x="month",
            y="pull_requests",
            title="Monthly Pull Request Creation",
            labels={
                "month": "Month",
                "pull_requests": "Pull Requests"
            }
        )

        st.plotly_chart(
            pr_chart,
            use_container_width=True
        )

    else:
        st.info("No monthly pull request activity available.")

# ==========================================
# REPOSITORY COMPARISON
# ==========================================

st.markdown("---")
st.header("⚖️ Repository Comparison")

st.write(
    "Compare two public GitHub repositories using "
    "their collected metrics and experimental health scores."
)

col1, col2 = st.columns(2)

with col1:

    repo_a = st.text_input(
        "First Repository URL",
        placeholder="https://github.com/pallets/flask",
        key="compare_repo_a"
    )

with col2:

    repo_b = st.text_input(
        "Second Repository URL",
        placeholder="https://github.com/django/django",
        key="compare_repo_b"
    )


if st.button("Compare Repositories", type="primary"):

    if not repo_a.strip() or not repo_b.strip():

        st.warning("Please enter both repository URLs.")

    elif repo_a.strip().rstrip("/") == repo_b.strip().rstrip("/"):

        st.warning("Please enter two different repository URLs.")

    else:

        try:

            with st.spinner(
                "Analyzing both repositories... Please wait."
            ):

                metrics_a = run_analysis(
                    repo_a.strip(),
                    per_page=100,
                    max_pages=5
                )

                metrics_b = run_analysis(
                    repo_b.strip(),
                    per_page=100,
                    max_pages=5
                )

            st.session_state["comparison"] = {
                "repo_a": repo_a.strip(),
                "repo_b": repo_b.strip(),
                "metrics_a": metrics_a,
                "metrics_b": metrics_b
            }

            st.success("Repository comparison completed!")

        except Exception as error:  # noqa: BLE001

            st.error(f"Comparison failed: {error}")


# ==========================================
# COMPARISON RESULTS
# ==========================================

if "comparison" in st.session_state:

    comparison = st.session_state["comparison"]

    metrics_a = comparison["metrics_a"]
    metrics_b = comparison["metrics_b"]

    name_a = comparison["repo_a"].rstrip("/").split("/")[-1]
    name_b = comparison["repo_b"].rstrip("/").split("/")[-1]

    st.markdown("---")
    st.subheader("📊 Comparison Results")

    st.write(f"**{name_a}** vs **{name_b}**")

    col1, col2 = st.columns(2)

    col1.metric(
        f"{name_a} Health Score",
        f'{metrics_a["health_score"]}/100'
    )

    col2.metric(
        f"{name_b} Health Score",
        f'{metrics_b["health_score"]}/100'
    )

    # Activity Comparison

    comparison_data = {
        "Repository": [
            name_a, name_a, name_a,
            name_b, name_b, name_b
        ],
        "Category": [
            "Commits", "Issues", "Pull Requests",
            "Commits", "Issues", "Pull Requests"
        ],
        "Count": [
            metrics_a["total_commits"],
            metrics_a["total_issues"],
            metrics_a["total_pull_requests"],
            metrics_b["total_commits"],
            metrics_b["total_issues"],
            metrics_b["total_pull_requests"]
        ]
    }

    fig = px.bar(
        comparison_data,
        x="Category",
        y="Count",
        color="Repository",
        barmode="group",
        title="Repository Activity Comparison",
        text="Count"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Health Score Component Comparison

    score_data = {
        "Component": [
            "Activity",
            "Issues",
            "Pull Requests",
            "Contributors"
        ],
        name_a: [
            metrics_a["activity_score"],
            metrics_a["issue_score"],
            metrics_a["pr_score"],
            metrics_a["contributor_score"]
        ],
        name_b: [
            metrics_b["activity_score"],
            metrics_b["issue_score"],
            metrics_b["pr_score"],
            metrics_b["contributor_score"]
        ]
    }

    fig_scores = px.bar(
        score_data,
        x="Component",
        y=[name_a, name_b],
        barmode="group",
        title="Health Score Component Comparison"
    )

    st.plotly_chart(fig_scores, use_container_width=True)

    # Detailed Comparison Table

    st.subheader("Detailed Comparison")

    comparison_table = {
        "Metric": [
            "Total Commits",
            "Total Issues",
            "Total Pull Requests",
            "Total Contributors",
            "Open Issues",
            "Closed Issues",
            "Open Pull Requests",
            "Closed Pull Requests",
            "Merged Pull Requests",
            "PR Merge Rate (%)",
            "Health Score"
        ],
        name_a: [
            metrics_a["total_commits"],
            metrics_a["total_issues"],
            metrics_a["total_pull_requests"],
            metrics_a["total_contributors"],
            metrics_a["open_issues"],
            metrics_a["closed_issues"],
            metrics_a["open_pull_requests"],
            metrics_a["closed_pull_requests"],
            metrics_a["merged_pull_requests"],
            metrics_a["pull_request_merge_rate_percent"],
            metrics_a["health_score"]
        ],
        name_b: [
            metrics_b["total_commits"],
            metrics_b["total_issues"],
            metrics_b["total_pull_requests"],
            metrics_b["total_contributors"],
            metrics_b["open_issues"],
            metrics_b["closed_issues"],
            metrics_b["open_pull_requests"],
            metrics_b["closed_pull_requests"],
            metrics_b["merged_pull_requests"],
            metrics_b["pull_request_merge_rate_percent"],
            metrics_b["health_score"]
        ]
    }

    st.dataframe(
        comparison_table,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Both repositories are analyzed using the same collection limits. "
        "Results represent collected samples, not necessarily complete "
        "repository histories. Health Scores are experimental heuristics."
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "DevPulse AI | Built with Python, GitHub API, Streamlit & Plotly"
)
