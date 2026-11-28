# Agent Instructions

Sortinator is a sorting algorithm visualizer that animates seven algorithms on a random list in a desktop pygame-ce window.

## Commands

- `just setup`: Installs the dependencies.
- `just install`: Installs the Python dependencies from the lockfile.
- `just start`: Opens the visualizer window.
- `just check`: Lints, formats, and type-checks the code.
- `just test`: Runs the unit tests for the sorting algorithms.

## Stack

Python 3.13 with pygame-ce for rendering, managed with uv and checked with Ruff, ty, and unittest.

## Rules

- Write each algorithm in [`algorithms.py`](src/algorithms.py) as a generator that sorts the list in place and yields a dictionary of bar indexes to highlight colors for each step. The tests check that every step keeps the same values.
- Import `drawing` only after `pygame.font.init()`, since `Drawing.FONT` is created at import time.
- Keep `icon.ico` at the repository root; the window loads it from there.

## Documentation

- [Product Specifications](PRODUCT.md)
- [Design System](DESIGN.md)
- [Documentation Guidelines](docs/README.md)
