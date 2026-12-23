from collections.abc import Callable, Generator
from dataclasses import dataclass
from enum import Enum
from typing import NamedTuple


class Action(Enum):
    """What a step does, with the comparisons, swaps, and writes it counts as."""

    # The names keep `PLACE` and `SHIFT` apart, since enum members with equal values are aliases.
    COMPARE = ("compare", 1, 0, 0)
    PLACE = ("place", 0, 0, 1)  # writes `second` at `first`; the rest move along
    SETTLE = ("settle", 0, 0, 0)  # costs nothing; reports positions that are final
    SHIFT = ("shift", 0, 0, 1)  # writes `first` at `second`; the held value moves back
    SWAP = ("swap", 0, 1, 2)

    def __init__(self, _name, comparisons, swaps, writes):
        self.comparisons = comparisons
        self.swaps = swaps
        self.writes = writes
        self.cost = comparisons + writes


class Step(NamedTuple):
    action: Action
    first: int = 0
    second: int = 0
    note: str = ""
    area: range = range(0)  # positions being worked on
    area_name: str = ""
    marked: int | None = None  # position of the pivot, minimum, or held value
    settled: range = range(0)  # positions that now hold their final value


type Steps = Generator[Step]


def bubble_sort(values: list[int]) -> Steps:
    for end in range(len(values) - 1, 0, -1):
        area = range(end + 1)
        swapped = False

        for j in range(end):
            left, right = values[j], values[j + 1]
            details = (area, "Not sorted yet")

            if left > right:
                note = f"{left} is larger than {right}, so they swap."
                yield Step(Action.COMPARE, j, j + 1, note, *details)
                values[j], values[j + 1] = right, left
                swapped = True
                note = f"Swap {left} and {right}."
                yield Step(Action.SWAP, j, j + 1, note, *details)
            else:
                note = f"{left} and {right} are already in order."
                yield Step(Action.COMPARE, j, j + 1, note, *details)

        # A pass without swaps means everything left is in order.
        if not swapped:
            break
        yield _settle(end)

    yield _settle(0, len(values))


def insertion_sort(values: list[int]) -> Steps:
    for i in range(1, len(values)):
        yield from _insert(values, i, 1, "In order so far", range(i + 1))
    yield _settle(0, len(values))


def selection_sort(values: list[int]) -> Steps:
    for i in range(len(values) - 1):
        area = range(i, len(values))
        smallest = i

        for j in range(i + 1, len(values)):
            previous, current = smallest, values[j]
            if current < values[smallest]:
                note = f"{current} is smaller than {values[smallest]}, so it is the new smallest."
                smallest = j
            else:
                note = f"{current} is not smaller than {values[smallest]}, so keep looking."
            yield Step(
                Action.COMPARE, previous, j, note, area, "Not sorted yet", smallest
            )

        if smallest != i:
            note = f"Swap {values[smallest]}, the smallest, to the front."
            values[i], values[smallest] = values[smallest], values[i]
            yield Step(Action.SWAP, i, smallest, note, area, "Not sorted yet", i)
        yield _settle(i)

    yield _settle(0, len(values))


def heap_sort(values: list[int]) -> Steps:
    for i in range(len(values) // 2 - 1, -1, -1):
        yield from _sift_down(values, i, len(values), "Building the heap")

    for end in range(len(values) - 1, 0, -1):
        note = f"Move {values[0]}, the largest, to the end."
        values[0], values[end] = values[end], values[0]
        yield Step(Action.SWAP, 0, end, note, range(end + 1), "Heap")
        yield _settle(end)
        yield from _sift_down(values, 0, end, "Heap")

    yield _settle(0, len(values))


def _sift_down(values: list[int], parent: int, size: int, area_name: str) -> Steps:
    details = (range(size), area_name)

    while (left := 2 * parent + 1) < size:
        largest = parent

        for child in range(left, min(left + 2, size)):
            previous, current = largest, values[child]
            if values[largest] < current:
                note = f"{current} is larger than {values[largest]}, so it should be above it."
                largest = child
            else:
                note = f"{current} is not larger than {values[largest]}, so it stays below."
            yield Step(Action.COMPARE, previous, child, note, *details)

        if largest == parent:
            return

        note = f"Swap {values[largest]} up and {values[parent]} down."
        values[parent], values[largest] = values[largest], values[parent]
        yield Step(Action.SWAP, parent, largest, note, *details)
        parent = largest


def merge_sort(values: list[int]) -> Steps:
    """Counts one write per value per merge.

    This is what an implementation that merges back and forth between two lists does. The bars show the merged values followed by what is left of each half, so no value disappears.
    """
    yield from _merge_sort(values, 0, len(values) - 1)
    yield _settle(0, len(values))


def _merge_sort(values: list[int], start: int, end: int) -> Steps:
    if start >= end:
        return

    middle = (start + end) // 2
    yield from _merge_sort(values, start, middle)
    yield from _merge_sort(values, middle + 1, end)
    yield from _merge(values, start, middle, end)


def _merge(values: list[int], start: int, middle: int, end: int) -> Steps:
    details = (range(start, end + 1), "Merging two sorted halves")
    is_last_merge = len(details[0]) == len(values)
    right = middle + 1

    for target in range(start, end + 1):
        source = target
        reason = "is the only half left"

        if target < right <= end:
            left_value, right_value = values[target], values[right]
            if right_value < left_value:
                source = right
                reason = "is smaller"
            else:
                reason = "is smaller" if left_value < right_value else "is equal"
            note = f"Compare {left_value} and {right_value}, the next in each half."
            yield Step(Action.COMPARE, target, right, note, *details)

        value = values.pop(source)
        values.insert(target, value)
        if source > target:
            right += 1

        if reason == "is smaller":
            note = f"{value} is smaller, so it goes next."
        elif reason == "is equal":
            note = f"They are equal, so the {value} on the left goes first."
        else:
            note = f"The other half is used up, so {value} goes next."
        yield Step(Action.PLACE, target, source, note, *details)
        if is_last_merge:
            yield _settle(target)


def quick_sort(values: list[int]) -> Steps:
    # A stack instead of recursion, since a sorted list needs one level per value.
    pending = [(0, len(values) - 1)]

    while pending:
        low, high = pending.pop()
        if low < high:
            pivot = yield from _partition(values, low, high)
            pending.append((pivot + 1, high))
            pending.append((low, pivot - 1))
        elif low == high:
            yield _settle(low)


def _partition(values: list[int], low: int, high: int) -> Generator[Step, None, int]:
    details = (range(low, high + 1), "Splitting around the pivot")
    pivot = values[high]
    boundary = low

    for current in range(low, high):
        value = values[current]
        if value > pivot:
            note = (
                f"{value} is larger than the pivot {pivot}, so it stays on the right."
            )
            yield Step(Action.COMPARE, current, high, note, *details, high)
            continue

        note = f"{value} is not larger than the pivot {pivot}, so it goes on the left."
        yield Step(Action.COMPARE, current, high, note, *details, high)
        if current != boundary:
            note = f"Swap {value} into the left side."
            values[boundary], values[current] = value, values[boundary]
            yield Step(Action.SWAP, boundary, current, note, *details, high)
        boundary += 1

    if boundary != high:
        note = f"Swap the pivot {pivot} between the two sides."
        values[boundary], values[high] = pivot, values[boundary]
        yield Step(Action.SWAP, boundary, high, note, *details, boundary)
    yield _settle(boundary)
    return boundary


def shell_sort(values: list[int]) -> Steps:
    gap = len(values) // 2

    while gap > 0:
        for i in range(gap, len(values)):
            yield from _insert(values, i, gap, f"Comparing {gap} apart")
        gap //= 2

    yield _settle(0, len(values))


def _insert(
    values: list[int], i: int, gap: int, area_name: str, area: range | None = None
) -> Steps:
    """Hold the value at `i` and move it left in jumps of `gap` until it fits.

    A held value is drawn in the gap it left, so shifting its neighbor is one write, and putting it down is another.
    """
    held = values[i]
    j = i

    while j >= gap:
        current = values[j - gap]
        details = (area or range(j - gap, j + 1), area_name)

        if held >= current:
            note = f"{current} is not larger than {held}, so {held} stays here."
            yield Step(Action.COMPARE, j - gap, j, note, *details, j)
            break

        note = f"{current} is larger than {held}, so it moves right."
        yield Step(Action.COMPARE, j - gap, j, note, *details, j)
        values[j - gap], values[j] = held, current
        note = f"Move {current} right."
        yield Step(Action.SHIFT, j - gap, j, note, *details, j - gap)
        j -= gap

    if j != i:
        details = (area or range(j, j + 1), area_name)
        yield Step(Action.PLACE, j, j, f"Put {held} down here.", *details)


def _settle(start: int, stop: int | None = None) -> Step:
    settled = range(start, start + 1 if stop is None else stop)
    return Step(Action.SETTLE, settled=settled)


@dataclass(frozen=True)
class Algorithm:
    name: str
    sort: Callable[[list[int]], Steps]
    summary: str
    average: str
    best: str
    worst: str
    stable: bool
    in_place: bool
    marked_name: str = ""


ALGORITHMS = (
    Algorithm(
        "Bubble Sort",
        bubble_sort,
        "Swaps neighbors that are out of order, so the largest value ends up last.",
        average="O(n²)",
        best="O(n)",
        worst="O(n²)",
        stable=True,
        in_place=True,
    ),
    Algorithm(
        "Insertion Sort",
        insertion_sort,
        "Holds the next value and moves it left until it fits.",
        average="O(n²)",
        best="O(n)",
        worst="O(n²)",
        stable=True,
        in_place=True,
        marked_name="Held value",
    ),
    Algorithm(
        "Selection Sort",
        selection_sort,
        "Looks for the smallest value that is left and swaps it to the front.",
        average="O(n²)",
        best="O(n²)",
        worst="O(n²)",
        stable=False,
        in_place=True,
        marked_name="Smallest so far",
    ),
    Algorithm(
        "Heap Sort",
        heap_sort,
        "Arranges the values so the largest is first, moves it to the end, and repeats.",
        average="O(n log n)",
        best="O(n log n)",
        worst="O(n log n)",
        stable=False,
        in_place=True,
    ),
    Algorithm(
        "Merge Sort",
        merge_sort,
        "Splits the list in half, sorts each half, and merges them using a second list.",
        average="O(n log n)",
        best="O(n log n)",
        worst="O(n log n)",
        stable=True,
        in_place=False,
    ),
    Algorithm(
        "Quick Sort",
        quick_sort,
        "Splits the list around its last value, the pivot, then repeats on each side.",
        average="O(n log n)",
        best="O(n log n)",
        worst="O(n²)",
        stable=False,
        in_place=True,
        marked_name="Pivot",
    ),
    Algorithm(
        "Shell Sort",
        shell_sort,
        "Runs an insertion sort on values far apart, then ever closer together.",
        average="O(n^1.5)",
        best="O(n log n)",
        worst="O(n²)",
        stable=False,
        in_place=True,
        marked_name="Held value",
    ),
)
