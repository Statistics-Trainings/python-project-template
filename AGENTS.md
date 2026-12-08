# AGENTS.md

- Python 3.12 with uv. Run code with `uv run`, add packages with `uv add`.
- Functions live in `src/my_project/`, pipeline steps in `scripts/`, reports in `reports/`.
- Read paths and settings from `src/my_project/config.py` and `config.toml`. Never hard-code paths.
- `uv run python run_all.py` runs the whole project. Run `uv run pytest` and `uv run ruff check .` after every change and fix failures before you finish.
- Never open or print files in `data/`. Describe data by their columns and counts.
- Never write API keys or passwords into any file except `.env`.
- Collect from websites only what their terms of use and `robots.txt` allow, with a pause between requests.
