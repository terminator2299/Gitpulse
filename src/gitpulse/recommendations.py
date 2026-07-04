"""Recommendation builder for GitPulse."""

from __future__ import annotations

from gitpulse.models import Repository


def build_recommendations(repository: Repository, missing_messages: list[str]) -> list[str]:
    """Build prioritized recommendations for a repository."""
    recommendations: list[str] = []

    if not repository.files.has_readme:
        recommendations.append("Start with a strong README containing problem, setup, screenshots, and demo link.")

    if repository.files.has_generated_junk:
        recommendations.append("Clean committed generated files first, then update .gitignore.")

    if not repository.files.has_tests:
        recommendations.append("Add a small test suite around the most important logic.")

    if not repository.files.has_ci:
        recommendations.append("Add GitHub Actions so every push runs linting and tests.")

    if not repository.license_name:
        recommendations.append("Add a license so other developers know how the code can be used.")

    if not repository.files.has_changelog:
        recommendations.append("Create CHANGELOG.md before tagging the first release.")

    if repository.days_since_push is not None and repository.days_since_push > 180:
        recommendations.append("Either revive this repository with a meaningful update or archive it.")

    if repository.fork:
        recommendations.append("Forked repositories are less useful for portfolio scoring unless you have clear original contributions.")

    if not recommendations:
        recommendations.append("This repository looks healthy. Consider adding a release and a short demo video.")

    # Keep the output focused.
    return recommendations[:5] or missing_messages[:3]
