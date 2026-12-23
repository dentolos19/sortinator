# 0002. Operations as the Unit of Time

- Status: Accepted
- Date: 2026-12-23

## Context

The animation showed one step per frame, but each algorithm chose what a step was. Bubble Sort showed every swap, while Insertion Sort hid a whole insertion in one step and looked 46 times faster on the same list. That made the animation misleading for comparing algorithms, and sorts that moved nothing showed no steps at all.

## Decision

Every step is one comparison, one write, or one swap. A comparison or a write is one operation, and a swap is two because it writes two values. Playback gives every algorithm the same number of operations per second, and the same number at any moment while comparing.

Measuring real time was the alternative. It depends on the machine and on how each algorithm is written in Python, and it cannot be slowed down to explain a step.

Steps are recorded before playing and applied or undone one at a time. This gives an exact total for the timeline and makes stepping back possible without keeping a copy of the list for each step.

## Consequences

- Work other than comparisons and writes, such as Merge Sort's second list, is not counted.
- Two operations are treated as equal, although real costs differ by machine and data.
- Values that an algorithm holds outside the list are drawn in the gap they left, so no bar disappears.
- New algorithms have to report every comparison and write, or they look faster than they are.
