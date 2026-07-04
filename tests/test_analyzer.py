from datetime import datetime, timezone

from gitpulse.analyzer import analyze_repositories
from gitpulse.models import Repository, RepositoryFiles


def test_analyze_repositories_returns_language_counts() -> None:
    repos = [
        Repository(
            name="one",
            full_name="user/one",
            html_url="https://github.com/user/one",
            description="One",
            language="Python",
            topics=[],
            stargazers_count=0,
            forks_count=0,
            open_issues_count=0,
            archived=False,
            fork=False,
            private=False,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
            pushed_at=datetime.now(timezone.utc),
            license_name=None,
            default_branch="main",
            files=RepositoryFiles(),
        ),
        Repository(
            name="two",
            full_name="user/two",
            html_url="https://github.com/user/two",
            description="Two",
            language="JavaScript",
            topics=[],
            stargazers_count=0,
            forks_count=0,
            open_issues_count=0,
            archived=False,
            fork=False,
            private=False,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
            pushed_at=datetime.now(timezone.utc),
            license_name=None,
            default_branch="main",
            files=RepositoryFiles(),
        ),
    ]

    analysis = analyze_repositories("user", repos)

    assert analysis.username == "user"
    assert analysis.language_counts["Python"] == 1
    assert analysis.language_counts["JavaScript"] == 1
    assert analysis.recently_active_count == 2
