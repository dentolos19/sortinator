set dotenv-load
set dotenv-filename := dotenv_file
set dotenv-override

environment := ""
dotenv_file := if environment == "" { ".env" } else { ".env." + environment }

setup: install

install:
    uv sync --frozen

start:
    uv run src/main.py

check:
    uv run ruff check --fix && uv run ruff format && uv run ty check

test:
    uv run python -m unittest discover -s tests

secure:
    uv audit --frozen
    uvx semgrep@1.189.0 scan --metrics off --error --quiet --config p/python --config p/security-audit
