<img alt="Sortinator" src="banner.png">

---

Sortinator is a desktop sorting algorithm visualizer for anyone learning or comparing how sorting algorithms work. It draws a list of values as bars, animates every comparison and write, and says what each step does. See the [demo recording](docs/demo.gif).

## Features

- **Algorithms**: Bubble, Insertion, Selection, Heap, Merge, Quick, and Shell Sort.
- **Playback**: Pause, step either way, drag the timeline, and run from 1 to 3,000 operations per second.
- **Explanation**: Marks the values being compared, moved, or held and the ones in their final place, and counts comparisons, swaps, and writes.
- **Comparison**: Runs any of the algorithms on the same list with the same number of operations each.
- **Lists**: 10 to 200 values in random, nearly sorted, reversed, or sorted order, or with few different values.
- **Accessibility**: Colors that work for color-blind people, a shape for every color, and a key for every button.

## Tech Stack

- [pygame-ce](https://pyga.me) for the window, input, and drawing.
- [uv](https://docs.astral.sh/uv), [Ruff](https://docs.astral.sh/ruff), and [ty](https://docs.astral.sh/ty) for Python dependencies, linting, formatting, and type checking.

## Getting Started

### Prerequisites

- [uv](https://docs.astral.sh/uv) with Python 3.13 or newer
- [Just](https://just.systems)

### Setup

1. Install the dependencies.

   ```sh
   just setup
   ```

2. Open the visualizer window.

   ```sh
   just start
   ```

## Documentation

- [Agent Instructions](AGENTS.md)
- [Product Specifications](PRODUCT.md)
- [Design System](DESIGN.md)
- [Documentation Guidelines](docs/README.md)

## License

Licensed under the [MIT License](LICENSE). The bundled Noto Sans fonts use the [SIL Open Font License](assets/fonts/OFL.txt).
