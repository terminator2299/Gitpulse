"""Template-based LinkedIn update generator."""

from __future__ import annotations

from gitpulse.models import ProfileAnalysis


def generate_linkedin_update(analysis: ProfileAnalysis) -> str:
    """Generate a simple weekly LinkedIn update from the analysis."""
    weakest = sorted(analysis.repository_scores, key=lambda item: item.score)[:3]
    weakest_lines = "\n".join(
        f"• {item.repository.name}: {item.score}/100 - {item.recommendations[0]}" for item in weakest
    )

    return f"""This week I started improving my GitHub portfolio in a more structured way.

I analyzed my public repositories and calculated a portfolio health score based on documentation, testing, automation, maintainability, hygiene, and release readiness.

Current GitHub portfolio score: {analysis.overall_score}/100
Repositories analyzed: {len(analysis.repositories)}
Recently active repositories: {analysis.recently_active_count}

Top improvement targets:
{weakest_lines if weakest_lines else "• No repositories found yet."}

I am also building GitPulse, a small dashboard that helps developers understand which repositories need attention and what to improve next.

Next step: clean up older repositories, add tests, and publish a proper first release."""
