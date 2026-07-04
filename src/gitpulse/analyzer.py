"""Profile analysis orchestration."""

from __future__ import annotations

from collections import Counter

from gitpulse.github_client import GitHubClient
from gitpulse.models import ProfileAnalysis, Repository
from gitpulse.scoring import score_repository


def analyze_repositories(username: str, repositories: list[Repository]) -> ProfileAnalysis:
    """Analyze already-fetched repositories."""
    repository_scores = [score_repository(repository) for repository in repositories]
    overall_score = (
        round(sum(score.score for score in repository_scores) / len(repository_scores))
        if repository_scores
        else 0
    )

    language_counts = Counter(repository.language or "Unknown" for repository in repositories)
    recently_active_count = sum(
        1
        for repository in repositories
        if repository.days_since_push is not None and repository.days_since_push <= 90
    )

    return ProfileAnalysis(
        username=username,
        repositories=repositories,
        repository_scores=sorted(repository_scores, key=lambda item: item.score, reverse=True),
        overall_score=overall_score,
        language_counts=dict(language_counts.most_common()),
        recently_active_count=recently_active_count,
    )


def analyze_github_profile(
    username: str,
    client: GitHubClient | None = None,
    max_repositories: int = 25,
) -> ProfileAnalysis:
    """Fetch and analyze a public GitHub profile."""
    github_client = client or GitHubClient()
    repositories = github_client.get_repositories(username=username, max_repositories=max_repositories)
    return analyze_repositories(username=username, repositories=repositories)
