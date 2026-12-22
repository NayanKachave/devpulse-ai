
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

st.subheader("Analyze a GitHub Repository")

repository_url = st.text_input(
    "GitHub Repository URL",
    placeholder="https://github.com/pallets/flask"
)

if st.button("Analyze Repository", type="primary"):

    if not repository_url.strip():
        st.warning("Please enter a GitHub repository URL.")

    else:
        try:
            with st.spinner("Analyzing repository... Please wait."):

                metrics = run_analysis(
                    repository_url,
                    per_page=100,
                    max_pages=5
                )

            st.session_state["metrics"] = metrics
            st.session_state["repository_url"] = repository_url

            st.success("Repository analysis completed!")

        except Exception as error:
            st.error(f"Analysis failed: {error}")


if "metrics" in st.session_state:

    metrics = st.session_state["metrics"]

    st.markdown("---")
    st.header("📊 Repository Health Report")

    st.caption(
        f'Repository: {st.session_state.get("repository_url", "")}'
    )

    # Repository Overview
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

    # Repository Health Score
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
        "This is an experimental heuristic score based on collected data, "
        "not an official GitHub rating."
    )

    # Health Score Breakdown
    st.subheader("Health Score Breakdown")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Activity", f'{metrics["activity_score"]}/30')
    col2.metric("Issues", f'{metrics["issue_score"]}/25')
    col3.metric("Pull Requests", f'{metrics["pr_score"]}/25')
    col4.metric("Contributors", f'{metrics["contributor_score"]}/20')


st.markdown("---")

st.caption("DevPulse AI | Built with Python, Streamlit & Plotly")
