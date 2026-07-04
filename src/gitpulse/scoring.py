"""Scoring logic for GitPulse."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from gitpulse.models import Repository, RepositoryScore
from gitpulse.recommendations import build_recommendations


@dataclass(frozen=True)
class ScoreRule:
    """A single repository scoring rule."""

    name: str
    category: str
    points: int
    passes: Callable[[Repository], bool]
    missing_message: str


RULES: tuple[ScoreRule, ...] = (
    ScoreRule(
        name="README",
        category="Documentation",
        points=10,
        passes=lambda repo: repo.files.has_readme,
        missing_message="Add a README with setup, usage, screenshots, and project purpose.",
    ),
    ScoreRule(
        name="Description",
        category="Documentation",
        points=8,
        passes=lambda repo: bool(repo.description and repo.description.strip()),
        missing_message="Add a short GitHub repository description.",
    ),
    ScoreRule(
        name="License",
        category="Documentation",
        points=8,
        passes=lambda repo: bool(repo.license_name),
        missing_message="Add an open-source license.",
    ),
    ScoreRule(
        name="Topics",
        category="Documentation",
        points=5,
        passes=lambda repo: len(repo.topics) >= 3,
        missing_message="Add at least three repository topics for discoverability.",
    ),
    ScoreRule(
        name="Tests",
        category="Testing",
        points=15,
        passes=lambda repo: repo.files.has_tests,
        missing_message="Add automated tests using pytest, unittest, Jest, or another test framework.",
    ),
    ScoreRule(
        name="CI workflow",
        category="Automation",
        points=15,
        passes=lambda repo: repo.files.has_ci,
        missing_message="Add a GitHub Actions workflow for tests and linting.",
    ),
    ScoreRule(
        name="Recent activity",
        category="Activity",
        points=10,
        passes=lambda repo: repo.days_since_push is not None and repo.days_since_push <= 90,
        missing_message="Make a meaningful update or archive the repository if it is no longer maintained.",
    ),
    ScoreRule(
        name="Dependency manifest",
        category="Maintainability",
        points=8,
        passes=lambda repo: repo.files.has_dependency_manifest,
        missing_message="Add a dependency manifest such as pyproject.toml, package.json, or requirements.txt.",
    ),
    ScoreRule(
        name="Source structure",
        category="Maintainability",
        points=7,
        passes=lambda repo: repo.files.has_source_directory,
        missing_message="Separate source code into a clear app, src, backend, frontend, or package folder.",
    ),
    ScoreRule(
        name="No generated junk",
        category="Hygiene",
        points=8,
        passes=lambda repo: not repo.files.has_generated_junk,
        missing_message="Remove committed generated files such as __pycache__, venv, node_modules, or .DS_Store.",
    ),
    ScoreRule(
        name="Changelog",
        category="Release readiness",
        points=4,
        passes=lambda repo: repo.files.has_changelog,
        missing_message="Add CHANGELOG.md to track releases and major changes.",
    ),
    ScoreRule(
        name="Security policy",
        category="Security",
        points=2,
        passes=lambda repo: repo.files.has_security_policy,
        missing_message="Add SECURITY.md to explain how vulnerabilities should be reported.",
    ),
)


def score_repository(repository: Repository) -> RepositoryScore:
    """Score a single repository using the current rule set."""
    total_points = sum(rule.points for rule in RULES)
    earned_points = 0
    passed: list[str] = []
    missing: list[str] = []
    category_totals: dict[str, int] = {}
    category_earned: dict[str, int] = {}

    for rule in RULES:
        category_totals[rule.category] = category_totals.get(rule.category, 0) + rule.points
        if rule.passes(repository):
            earned_points += rule.points
            category_earned[rule.category] = category_earned.get(rule.category, 0) + rule.points
            passed.append(rule.name)
        else:
            missing.append(rule.missing_message)

    score = round((earned_points / total_points) * 100) if total_points else 0
    category_scores = {
        category: round((category_earned.get(category, 0) / total) * 100)
        for category, total in category_totals.items()
    }

    return RepositoryScore(
        repository=repository,
        score=score,
        passed=passed,
        missing=missing,
        recommendations=build_recommendations(repository, missing),
        category_scores=category_scores,
    )
