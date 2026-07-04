from datetime import datetime, timezone

from gitpulse.models import Repository, RepositoryFiles
from gitpulse.scoring import score_repository


def build_repo(files: RepositoryFiles) -> Repository:
    return Repository(
        name="demo",
        full_name="user/demo",
        html_url="https://github.com/user/demo",
        description="A demo repository",
        language="Python",
        topics=["python", "streamlit", "dashboard"],
        stargazers_count=1,
        forks_count=0,
        open_issues_count=0,
        archived=False,
        fork=False,
        private=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        pushed_at=datetime.now(timezone.utc),
        license_name="MIT License",
        default_branch="main",
        files=files,
    )


def test_healthy_repository_scores_high() -> None:
    repo = build_repo(
        RepositoryFiles(
            has_readme=True,
            has_tests=True,
            has_ci=True,
            has_changelog=True,
            has_contributing=True,
            has_security_policy=True,
            has_dependency_manifest=True,
            has_lock_file=True,
            has_source_directory=True,
            has_generated_junk=False,
        )
    )

    result = score_repository(repo)

    assert result.score >= 90
    assert "README" in result.passed
    assert not any("Remove committed generated" in message for message in result.missing)


def test_repository_with_generated_junk_gets_recommendation() -> None:
    repo = build_repo(RepositoryFiles(has_readme=True, has_generated_junk=True))

    result = score_repository(repo)

    assert result.score < 80
    assert any("Clean committed generated files" in item for item in result.recommendations)
