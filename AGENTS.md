# Agent Instructions

Sortinator is a sorting algorithm visualizer that animates seven algorithms on a random list in a pygame window.

**Stack**: Python 3.13 with uv and pygame-ce, checked with Ruff and ty.

## Commands

- `just setup`: Install dependencies with uv.
- `just start`: Open the visualizer. The keymap is in the [README](README.md#keymap).
- `just check`: Lint, format, and type check.
- `uv run python -m unittest discover -s tests`: Run the unit tests.

## Code Map

- [main.py](src/main.py): Window loop, key bindings, and algorithm selection.
- [algorithms.py](src/algorithms.py): Sorting algorithms that yield each step for animation.
- [drawing.py](src/drawing.py) and [colors.py](src/colors.py): Rendering and colors.

## Documentation

- [README](README.md)
- [Documentation Guidelines](docs/README.md)
