from datetime import datetime, timezone

from gitpulse.analyzer import analyze_repositories
from gitpulse.linkedin_generator import generate_linkedin_update
from gitpulse.models import Repository, RepositoryFiles


def test_generate_linkedin_update_includes_score() -> None:
    repo = Repository(
        name="demo",
        full_name="user/demo",
        html_url="https://github.com/user/demo",
        description="Demo",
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
    )
    analysis = analyze_repositories("user", [repo])

    update = generate_linkedin_update(analysis)

    assert "Current GitHub portfolio score" in update
    assert "demo" in update
