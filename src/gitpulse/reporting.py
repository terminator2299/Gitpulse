"""Markdown reporting helpers."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone

from gitpulse.models import ProfileAnalysis


def profile_to_json(analysis: ProfileAnalysis) -> str:
    """Serialize a profile analysis to JSON."""
    return json.dumps(asdict(analysis), indent=2, default=str)


def profile_to_markdown(analysis: ProfileAnalysis) -> str:
    """Create a Markdown report for a profile analysis."""
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = [
        f"# GitPulse Report: {analysis.username}",
        "",
        f"Generated at: {generated_at}",
        "",
        f"Overall score: **{analysis.overall_score}/100**",
        f"Repositories analyzed: **{len(analysis.repositories)}**",
        f"Recently active repositories: **{analysis.recently_active_count}**",
        "",
        "## Repository Scores",
        "",
        "| Repository | Score | Language | Main recommendation |",
        "|---|---:|---|---|",
    ]

    for score in analysis.repository_scores:
        repo = score.repository
        recommendation = score.recommendations[0] if score.recommendations else "No recommendation"
        lines.append(f"| {repo.name} | {score.score} | {repo.language or 'Unknown'} | {recommendation} |")

    lines.extend(["", "## Languages", ""])
    for language, count in analysis.language_counts.items():
        lines.append(f"- {language}: {count}")

    return "\n".join(lines)
