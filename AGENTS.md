# Agent Instructions

Sortinator is a sorting algorithm visualizer that animates seven algorithms, alone or side by side, in a desktop pygame-ce window.

## Commands

- `just start`: Opens the visualizer window.
- `just check`: Lints, formats, and type-checks the code.
- `just test`: Runs the unit tests without opening a window.
- `uv run python -m unittest discover -s tests -p test_main.py`: Runs one test file.
- `just secure`: Checks for leaked secrets, vulnerable packages, unsafe workflows, and risky code. It needs Docker.

## Rules

- Write each algorithm in [`algorithms.py`](src/algorithms.py) as a generator that sorts the list in place and yields a `Step` for every comparison, swap, and write, right after making it. Leaving one out makes the algorithm look faster than it is. The tests check that every step keeps the same values and matches what happened to the list.
- Change an algorithm's stated complexity or stability only together with the algorithm. The tests measure both.
- Create a `Drawing` only after `pygame.init()`, since it loads the fonts.
- Draw through `Canvas` in points, never on the surface directly, or it comes out at the wrong size on high-density displays.
- Check visual changes without opening a window: set `SDL_VIDEODRIVER=dummy`, draw on a `pygame.Surface`, and save it with `pygame.image.save`.
- Keep `icon.ico` at the repository root; the window loads it from there.

## Documentation

- [Product Specifications](PRODUCT.md)
- [Design System](DESIGN.md)
- [Documentation Guidelines](docs/README.md)
