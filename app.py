from __future__ import annotations

import os

import pandas as pd
import plotly.express as px
import streamlit as st

from gitpulse.analyzer import analyze_github_profile
from gitpulse.github_client import GitHubClient, GitHubClientError
from gitpulse.linkedin_generator import generate_linkedin_update
from gitpulse.reporting import profile_to_json, profile_to_markdown

st.set_page_config(page_title="GitPulse", page_icon="📊", layout="wide")


def get_token_from_streamlit() -> str | None:
    """Read optional GitHub token from Streamlit secrets or environment variable."""
    try:
        token = st.secrets.get("GITHUB_TOKEN")
    except Exception:  # Streamlit raises when secrets are unavailable.
        token = None
    return token or os.getenv("GITHUB_TOKEN")


st.title("GitPulse")
st.caption("Analyze a public GitHub profile and find the repositories worth improving first.")

with st.sidebar:
    st.header("Settings")
    username = st.text_input("GitHub username", value="terminator2299")
    max_repositories = st.slider("Repositories to analyze", min_value=5, max_value=50, value=20, step=5)
    analyze_button = st.button("Analyze profile", type="primary")

    st.divider()
    st.write("Optional: set `GITHUB_TOKEN` in Streamlit secrets or environment variables for higher API limits.")

if not analyze_button:
    st.info("Enter a GitHub username and click **Analyze profile** to begin.")
    st.stop()

if not username.strip():
    st.error("Please enter a GitHub username.")
    st.stop()

client = GitHubClient(token=get_token_from_streamlit())

with st.spinner("Fetching public repositories and calculating portfolio health..."):
    try:
        analysis = analyze_github_profile(
            username=username.strip(),
            client=client,
            max_repositories=max_repositories,
        )
    except GitHubClientError as error:
        st.error(str(error))
        st.stop()
    except Exception as error:  # noqa: BLE001 - Keep the dashboard user-friendly.
        st.error(f"Something went wrong while analyzing the profile: {error}")
        st.stop()

if not analysis.repositories:
    st.warning("No public repositories were found for this username.")
    st.stop()

score_col, repo_col, active_col, language_col = st.columns(4)
score_col.metric("Portfolio score", f"{analysis.overall_score}/100")
repo_col.metric("Repositories analyzed", len(analysis.repositories))
active_col.metric("Active in 90 days", analysis.recently_active_count)
language_col.metric("Top language", next(iter(analysis.language_counts.keys()), "Unknown"))

st.divider()

score_rows = []
for repo_score in analysis.repository_scores:
    repo = repo_score.repository
    score_rows.append(
        {
            "Repository": repo.name,
            "Score": repo_score.score,
            "Language": repo.language or "Unknown",
            "Last push days ago": repo.days_since_push,
            "Stars": repo.stargazers_count,
            "Recommendation": repo_score.recommendations[0] if repo_score.recommendations else "",
            "URL": repo.html_url,
        }
    )

score_df = pd.DataFrame(score_rows)

left, right = st.columns([2, 1])

with left:
    st.subheader("Repository health")
    st.dataframe(
        score_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "URL": st.column_config.LinkColumn("Open"),
            "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100),
        },
    )

with right:
    st.subheader("Language mix")
    language_df = pd.DataFrame(
        [{"Language": language, "Repositories": count} for language, count in analysis.language_counts.items()]
    )
    fig = px.pie(language_df, names="Language", values="Repositories")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Top repositories to improve first")
weakest_scores = sorted(analysis.repository_scores, key=lambda item: item.score)[:5]
for item in weakest_scores:
    repo = item.repository
    with st.expander(f"{repo.name} - {item.score}/100", expanded=item == weakest_scores[0]):
        st.write(repo.description or "No description provided.")
        st.markdown(f"[Open repository]({repo.html_url})")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Passed checks**")
            if item.passed:
                for passed in item.passed:
                    st.success(passed)
            else:
                st.write("No checks passed yet.")

        with col2:
            st.markdown("**Recommended actions**")
            for recommendation in item.recommendations:
                st.warning(recommendation)

st.subheader("Category score details")
category_rows = []
for item in analysis.repository_scores:
    for category, score in item.category_scores.items():
        category_rows.append({"Repository": item.repository.name, "Category": category, "Score": score})

category_df = pd.DataFrame(category_rows)
if not category_df.empty:
    fig = px.bar(category_df, x="Repository", y="Score", color="Category", barmode="group")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("LinkedIn progress update")
linkedin_update = generate_linkedin_update(analysis)
st.text_area("Copy this and adjust it in your own voice", value=linkedin_update, height=280)

report_col1, report_col2 = st.columns(2)
with report_col1:
    st.download_button(
        "Download Markdown report",
        data=profile_to_markdown(analysis),
        file_name=f"gitpulse-{analysis.username}-report.md",
        mime="text/markdown",
    )
with report_col2:
    st.download_button(
        "Download JSON report",
        data=profile_to_json(analysis),
        file_name=f"gitpulse-{analysis.username}-report.json",
        mime="application/json",
    )
