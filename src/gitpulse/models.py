"""Data models for GitPulse."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def parse_github_datetime(value: str | None) -> datetime | None:
    """Parse a GitHub ISO timestamp safely."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


@dataclass(frozen=True)
class RepositoryFiles:
    """Important repository files and folders detected through GitHub Contents API."""

    has_readme: bool = False
    has_tests: bool = False
    has_ci: bool = False
    has_changelog: bool = False
    has_contributing: bool = False
    has_security_policy: bool = False
    has_dependency_manifest: bool = False
    has_lock_file: bool = False
    has_source_directory: bool = False
    has_generated_junk: bool = False


@dataclass(frozen=True)
class Repository:
    """Normalized repository data used by scoring and UI layers."""

    name: str
    full_name: str
    html_url: str
    description: str | None
    language: str | None
    topics: list[str]
    stargazers_count: int
    forks_count: int
    open_issues_count: int
    archived: bool
    fork: bool
    private: bool
    created_at: datetime | None
    updated_at: datetime | None
    pushed_at: datetime | None
    license_name: str | None
    default_branch: str
    files: RepositoryFiles = field(default_factory=RepositoryFiles)

    @property
    def days_since_push(self) -> int | None:
        """Return number of days since last push."""
        if not self.pushed_at:
            return None
        now = datetime.now(timezone.utc)
        return max((now - self.pushed_at).days, 0)

    @classmethod
    def from_api(cls, payload: dict[str, Any], files: RepositoryFiles | None = None) -> "Repository":
        """Create a Repository from a GitHub API repository payload."""
        license_payload = payload.get("license") or {}
        return cls(
            name=payload.get("name", ""),
            full_name=payload.get("full_name", ""),
            html_url=payload.get("html_url", ""),
            description=payload.get("description"),
            language=payload.get("language"),
            topics=list(payload.get("topics") or []),
            stargazers_count=int(payload.get("stargazers_count") or 0),
            forks_count=int(payload.get("forks_count") or 0),
            open_issues_count=int(payload.get("open_issues_count") or 0),
            archived=bool(payload.get("archived")),
            fork=bool(payload.get("fork")),
            private=bool(payload.get("private")),
            created_at=parse_github_datetime(payload.get("created_at")),
            updated_at=parse_github_datetime(payload.get("updated_at")),
            pushed_at=parse_github_datetime(payload.get("pushed_at")),
            license_name=license_payload.get("name") if isinstance(license_payload, dict) else None,
            default_branch=payload.get("default_branch") or "main",
            files=files or RepositoryFiles(),
        )


@dataclass(frozen=True)
class RepositoryScore:
    """Repository score with explainable passed and missing checks."""

    repository: Repository
    score: int
    passed: list[str]
    missing: list[str]
    recommendations: list[str]
    category_scores: dict[str, int]


@dataclass(frozen=True)
class ProfileAnalysis:
    """Full profile analysis result."""

    username: str
    repositories: list[Repository]
    repository_scores: list[RepositoryScore]
    overall_score: int
    language_counts: dict[str, int]
    recently_active_count: int
