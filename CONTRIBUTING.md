# Contributing

Thanks for considering a contribution to GitPulse.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
streamlit run app.py
```

## Quality checks

```bash
ruff check .
pytest
```

## Pull request checklist

- Add or update tests for scoring/recommendation changes.
- Keep rules easy to understand.
- Update the README if the UI or setup changes.
