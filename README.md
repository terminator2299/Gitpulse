# GitPulse

GitPulse is a Streamlit dashboard that analyzes a public GitHub profile and highlights which repositories are strongest, which ones need cleanup, and what to improve next.

It is designed as a practical portfolio-rebuilding project: visual enough for LinkedIn, simple enough to complete, and structured enough to show real engineering discipline.

## Features

- Analyze public GitHub repositories by username
- Calculate an overall GitHub portfolio score
- Score each repository across documentation, testing, automation, activity, maintainability, hygiene, release readiness, and security
- Show repository health in a visual dashboard
- Identify the top repositories to improve first
- Generate a weekly LinkedIn progress update
- Download Markdown and JSON reports
- Includes tests, Ruff linting, and GitHub Actions CI

## Screenshots

Add screenshots after running the app locally.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
streamlit run app.py
```

Open the local Streamlit URL in your browser, enter a GitHub username, and click **Analyze profile**.

## Optional GitHub token

Public GitHub API requests work without a token, but GitHub rate limits unauthenticated requests more strictly.

For higher limits, create a token and set it locally:

```bash
export GITHUB_TOKEN="your-token-here"
```

Or add it to Streamlit secrets:

```toml
GITHUB_TOKEN = "your-token-here"
```

Never commit tokens or `.streamlit/secrets.toml`.

## Scoring rules in v0.1

GitPulse currently checks whether repositories have:

- README
- Description
- License
- Topics
- Tests
- CI workflow
- Recent activity
- Dependency manifest
- Source directory structure
- No generated junk files
- Changelog
- Security policy

## Project structure

```text
gitpulse/
├── app.py
├── src/
│   └── gitpulse/
│       ├── analyzer.py
│       ├── github_client.py
│       ├── linkedin_generator.py
│       ├── models.py
│       ├── recommendations.py
│       ├── reporting.py
│       └── scoring.py
├── tests/
├── .github/workflows/ci.yml
├── pyproject.toml
└── README.md
```

## Development commands

```bash
ruff check .
pytest
```

## Roadmap

- Add GitHub repository comparison
- Add better activity charts
- Add contribution calendar-style visualization
- Add repository cleanup checklist export
- Add Streamlit Cloud deployment guide
- Add GitHub Action version later

## License

MIT
