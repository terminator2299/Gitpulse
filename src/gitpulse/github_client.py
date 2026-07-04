"""Small GitHub API client used by GitPulse."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import requests

from gitpulse.models import Repository, RepositoryFiles

GITHUB_API_URL = "https://api.github.com"


class GitHubClientError(RuntimeError):
    """Raised when GitHub API requests fail."""


@dataclass
class GitHubClient:
    """Minimal GitHub REST API client for public profile analysis."""

    token: str | None = None
    timeout_seconds: int = 15

    def __post_init__(self) -> None:
        if not self.token:
            self.token = os.getenv("GITHUB_TOKEN")

    @property
    def headers(self) -> dict[str, str]:
        """Headers for GitHub API requests."""
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "gitpulse-app",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _get(self, path_or_url: str, params: dict[str, Any] | None = None) -> requests.Response:
        """Perform a GET request."""
        url = path_or_url if path_or_url.startswith("http") else f"{GITHUB_API_URL}{path_or_url}"
        response = requests.get(url, headers=self.headers, params=params, timeout=self.timeout_seconds)
        if response.status_code == 404:
            raise GitHubClientError("GitHub user or repository was not found.")
        if response.status_code == 403:
            remaining = response.headers.get("X-RateLimit-Remaining")
            if remaining == "0":
                raise GitHubClientError(
                    "GitHub API rate limit reached. Add a GITHUB_TOKEN environment variable and try again."
                )
        if response.status_code >= 400:
            raise GitHubClientError(f"GitHub API request failed with status {response.status_code}.")
        return response

    def get_user(self, username: str) -> dict[str, Any]:
        """Fetch public GitHub user profile."""
        return self._get(f"/users/{username}").json()

    def get_repositories(self, username: str, max_repositories: int = 40) -> list[Repository]:
        """Fetch public repositories for a user and enrich them with important file checks."""
        raw_repositories: list[dict[str, Any]] = []
        page = 1
        per_page = min(max_repositories, 100)

        while len(raw_repositories) < max_repositories:
            response = self._get(
                f"/users/{username}/repos",
                params={
                    "sort": "updated",
                    "direction": "desc",
                    "per_page": per_page,
                    "page": page,
                },
            )
            page_payload = response.json()
            if not page_payload:
                break
            raw_repositories.extend(page_payload)
            if len(page_payload) < per_page:
                break
            page += 1

        repositories: list[Repository] = []
        for payload in raw_repositories[:max_repositories]:
            files = self.get_repository_files(payload["full_name"], payload.get("default_branch") or "main")
            repositories.append(Repository.from_api(payload, files=files))

        return repositories

    def get_repository_files(self, full_name: str, default_branch: str) -> RepositoryFiles:
        """Detect important files/folders in a public repository."""
        try:
            root_items = self._get(f"/repos/{full_name}/contents", params={"ref": default_branch}).json()
        except GitHubClientError:
            return RepositoryFiles()

        if not isinstance(root_items, list):
            return RepositoryFiles()

        root_names = {item.get("name", "").lower() for item in root_items}
        root_types = {item.get("name", "").lower(): item.get("type", "") for item in root_items}

        has_readme = any(name.startswith("readme") for name in root_names)
        has_changelog = any(name.startswith("changelog") for name in root_names)
        has_contributing = any(name.startswith("contributing") for name in root_names)
        has_security_policy = "security.md" in root_names or self._path_exists(full_name, ".github/SECURITY.md")
        has_ci = self._path_exists(full_name, ".github/workflows")

        test_names = {"tests", "test", "__tests__", "spec"}
        has_tests = any(name in test_names and root_types.get(name) == "dir" for name in root_names)

        dependency_manifests = {
            "pyproject.toml",
            "requirements.txt",
            "pipfile",
            "poetry.lock",
            "package.json",
            "pom.xml",
            "build.gradle",
            "go.mod",
            "cargo.toml",
        }
        has_dependency_manifest = bool(root_names.intersection(dependency_manifests))

        lock_files = {
            "poetry.lock",
            "pipfile.lock",
            "package-lock.json",
            "yarn.lock",
            "pnpm-lock.yaml",
            "uv.lock",
            "cargo.lock",
        }
        has_lock_file = bool(root_names.intersection(lock_files))

        source_dirs = {"src", "app", "apps", "backend", "frontend", "lib", "package", "packages"}
        has_source_directory = any(name in source_dirs and root_types.get(name) == "dir" for name in root_names)

        generated_junk = {
            "__pycache__",
            ".pytest_cache",
            ".ruff_cache",
            ".ds_store",
            "venv",
            ".venv",
            "env",
            "node_modules",
            "dist",
            "build",
        }
        has_generated_junk = bool(root_names.intersection(generated_junk))

        return RepositoryFiles(
            has_readme=has_readme,
            has_tests=has_tests,
            has_ci=has_ci,
            has_changelog=has_changelog,
            has_contributing=has_contributing,
            has_security_policy=has_security_policy,
            has_dependency_manifest=has_dependency_manifest,
            has_lock_file=has_lock_file,
            has_source_directory=has_source_directory,
            has_generated_junk=has_generated_junk,
        )

    def _path_exists(self, full_name: str, path: str) -> bool:
        """Return true when a repository path exists."""
        try:
            self._get(f"/repos/{full_name}/contents/{path}")
            return True
        except GitHubClientError:
            return False
