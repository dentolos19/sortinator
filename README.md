<img alt="Sortinator" src="banner.png">

---

Sortinator is a desktop sorting algorithm visualizer for anyone learning or comparing how sorting algorithms work. It draws a random list of 200 values as bars and animates each step of the chosen algorithm, highlighting the positions it touches. See the [demo recording](docs/demo.gif).

## Features

- **Algorithms**: Bubble, Insertion, Selection, Heap, Merge, Quick, and Shell Sort.
- **Animation**: Steps through the sort at 60 frames per second with the changed bars highlighted in green and red.
- **Controls**: <kbd>Space</kbd> starts or pauses sorting, <kbd>R</kbd> shuffles a new list, and <kbd>1</kbd> to <kbd>7</kbd> pick the algorithm.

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

Licensed under the [MIT License](LICENSE).
