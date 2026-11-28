# Product Specifications

## Purpose

Sortinator shows how common sorting algorithms work by animating each step on a list of bars, so their behavior can be watched and compared side by side.

## Users

- **Learners**: Students and developers who want to see how a sorting algorithm moves values.

## Core Features

- **List**: A random list of 200 integers from 0 to 100, drawn as bars whose heights match the values.
- **Algorithms**: Bubble, Insertion, Selection, Heap, Merge, Quick, and Shell Sort, defined in [`src/algorithms.py`](src/algorithms.py).
- **Animation**: One algorithm step per frame at up to 60 frames per second, with the bars touched by that step highlighted.
- **Status**: The name of the current algorithm is shown at the top of the window.

### Controls

| Key | Action |
| --- | --- |
| <kbd>Space</kbd> | Start or Pause Sorting |
| <kbd>R</kbd> | Shuffle a New List |
| <kbd>1</kbd> | Bubble Sort |
| <kbd>2</kbd> | Insertion Sort |
| <kbd>3</kbd> | Selection Sort |
| <kbd>4</kbd> | Heap Sort |
| <kbd>5</kbd> | Merge Sort |
| <kbd>6</kbd> | Quick Sort |
| <kbd>7</kbd> | Shell Sort |

- The algorithm can only be changed while sorting is paused.
- Pausing and starting again restarts the chosen algorithm on the current, partly sorted list.

## Scope

- Key bindings and the main loop live in [`src/main.py`](src/main.py).
- The list length and value range are constants in code.

### Out of Scope

- Settings for list size, value range, or animation speed.
- Comparison or swap counters, timing, and sound.
- Running more than one algorithm at once.
