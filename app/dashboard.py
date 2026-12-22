
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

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

        except Exception as error:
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

    # Repository Activity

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

    # Pull Request Analysis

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

    # Health Score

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

        # Top Contributors Chart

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

        # Contributor Ranking Table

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

        except Exception as error:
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
