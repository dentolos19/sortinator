environment := ""

setup:
    uv sync --frozen

start:
    uv run src/main.py

check:
    uv run ruff check --fix && uv run ruff format && uv run ty check

test:
    uv run python -m unittest discover -s tests

secure:
    uv run --script scripts/security.py
