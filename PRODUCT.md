# Product Specifications

## Purpose

Sortinator shows how common sorting algorithms work by animating each step on a list of bars, so their behavior can be watched, stepped through, and compared side by side.

## Users

- **Learners**: Students and developers who want to see how a sorting algorithm moves values.

## Core Features

- **Algorithms**: Bubble, Insertion, Selection, Heap, Merge, Quick, and Shell Sort, defined in [`src/algorithms.py`](src/algorithms.py). Each one states its complexity, whether it is stable, and whether it works in place, and the tests check those facts.
- **List**: 10 to 200 integers from 0 to 100 in a random, nearly sorted, reversed, or sorted order, or with few different values.
- **Playback**: Start, pause, step either way, start over, or drag the timeline to any moment, at 1 to 3,000 operations per second.
- **Explanation**: The bars being compared, moved, or held are marked, along with the part being worked on and the values in their final place. A sentence says what the current step does.
- **Counters**: Comparisons, swaps, and writes so far.
- **Comparison**: Any of the algorithms on the same list at once. Every one gets the same number of operations, as recorded in [Operations as the Unit of Time](docs/decisions/0002-operations-as-the-unit-of-time.md).

### Controls

Every action has a button and a key.

| Key | Action |
| --- | --- |
| <kbd>Space</kbd> | Start, Pause, or Replay |
| <kbd>←</kbd> <kbd>→</kbd> | Step Back or Forward |
| <kbd>B</kbd> | Start Over |
| <kbd>↓</kbd> <kbd>↑</kbd> | Slower or Faster |
| <kbd>R</kbd> | New List |
| <kbd>L</kbd> | Change the List's Order |
| <kbd>[</kbd> <kbd>]</kbd> | Fewer or More Values |
| <kbd>C</kbd> | Compare Algorithms |
| <kbd>1</kbd> to <kbd>7</kbd> | Pick an Algorithm, or Add or Remove It While Comparing |

- Pausing keeps the place, and starting again continues from it.
- Changing the algorithm starts over on the same list.

## Scope

- Key bindings and the main loop live in [`src/main.py`](src/main.py), list settings in [`src/lists.py`](src/lists.py), and speeds in [`src/playback.py`](src/playback.py).

### Out of Scope

- Custom lists or value ranges.
- Measured running time and sound.
- Saving settings between runs.
