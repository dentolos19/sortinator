# Agent Instructions

Sortinator is a sorting algorithm visualizer that animates seven algorithms on a random list in a desktop pygame-ce window.

## Commands

- `just start`: Opens the visualizer window.
- `just check`: Lints, formats, and type-checks the code.
- `just test`: Runs the unit tests without opening a window.
- `uv run python -m unittest tests/test_main.py`: Runs one test file.
- `just secure`: Checks the dependencies for known vulnerabilities and scans the code with Semgrep.

## Rules

- Write each algorithm in [`algorithms.py`](src/algorithms.py) as a generator that sorts the list in place and yields a dictionary of bar indexes to highlight colors for each step. The tests check that every step keeps the same values.
- Create a `Drawing` only after `pygame.init()`, since it loads the font and opens the window.
- Keep `icon.ico` at the repository root; the window loads it from there.

## Documentation

- [Product Specifications](PRODUCT.md)
- [Design System](DESIGN.md)
- [Documentation Guidelines](docs/README.md)
