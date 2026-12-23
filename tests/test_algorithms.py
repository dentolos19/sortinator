import random
import unittest
from collections import Counter

import support  # noqa: F401 - Prepares the import path and the display.

import algorithms
from algorithms import ALGORITHMS, Action, Algorithm

SAMPLES = (
    [],
    [1],
    [2, 1],
    [5, 2, 4, 1, 3],
    [3, 1, 3, 2, 1],
    [5, 4, 3, 2, 1],
    [1, 2, 3, 4, 5, 6],
    [7] * 9,
    random.Random(1).choices(range(-20, 20), k=60),
)


class Tagged(int):
    """A number that remembers where it started, to tell equal values apart."""

    start: int


def tag(values: list[int]) -> list[int]:
    tagged = []
    for start, value in enumerate(values):
        item = Tagged(value)
        item.start = start
        tagged.append(item)
    return tagged


def count(algorithm: Algorithm, values: list[int]) -> tuple[int, int]:
    comparisons = writes = 0
    for step in algorithm.sort(values.copy()):
        comparisons += step.action.comparisons
        writes += step.action.writes
    return comparisons, writes


def interleave(length: int) -> list[int]:
    """The worst list for halving gaps, which never compare odd and even positions until the last pass."""
    values = [0] * length
    values[0::2] = range(length // 2)
    values[1::2] = range(length // 2, length)
    return values


def balance(values: list[int]) -> list[int]:
    """Order distinct sorted values so that the last one always splits them in half."""
    if len(values) < 2:
        return values
    middle = len(values) // 2
    left, right = balance(values[:middle]), balance(values[middle + 1 :])
    # Partitioning swaps the pivot with the first larger value, which ends up last.
    return left + right[-1:] + right[:-1] + [values[middle]]


class SortingTests(unittest.TestCase):
    def test_every_step_preserves_values_and_sorts(self):
        for algorithm in ALGORITHMS:
            for sample in SAMPLES:
                with self.subTest(algorithm=algorithm.name, sample=sample):
                    values = sample.copy()
                    for _ in algorithm.sort(values):
                        self.assertEqual(Counter(values), Counter(sample))
                    self.assertEqual(values, sorted(sample))

    def test_every_step_describes_what_it_did(self):
        for algorithm in ALGORITHMS:
            for sample in SAMPLES:
                with self.subTest(algorithm=algorithm.name, sample=sample):
                    self.check_steps(algorithm, sample)

    def check_steps(self, algorithm: Algorithm, sample: list[int]):
        values = sample.copy()
        before = values.copy()
        positions = range(len(values))

        for step in algorithm.sort(values):
            if step.action is Action.SETTLE:
                self.assertLessEqual(set(step.settled), set(positions))
                self.assertEqual(values, before)
                continue

            self.assertIn(step.first, positions)
            self.assertIn(step.second, positions)
            self.assertIn(step.first, step.area)
            self.assertIn(step.second, step.area)
            self.assertLessEqual(set(step.area), set(positions))
            self.assertTrue(step.note and step.area_name)
            if step.marked is not None:
                self.assertIn(step.marked, positions)
                self.assertTrue(algorithm.marked_name)

            expected = before.copy()
            if step.action is Action.PLACE:
                expected.insert(step.first, expected.pop(step.second))
            elif step.action is not Action.COMPARE:
                expected[step.first] = before[step.second]
                expected[step.second] = before[step.first]
            self.assertEqual(values, expected)
            if step.action is not Action.PLACE:
                self.assertNotEqual(step.first, step.second)
            before = values.copy()

    def test_settled_positions_never_change_again(self):
        for algorithm in ALGORITHMS:
            for sample in SAMPLES:
                with self.subTest(algorithm=algorithm.name, sample=sample):
                    values, settled = sample.copy(), set()
                    for step in algorithm.sort(values):
                        settled.update(step.settled)
                        for position in settled:
                            self.assertEqual(values[position], sorted(sample)[position])
                    self.assertEqual(settled, set(range(len(sample))))

    def test_quick_sort_handles_long_sorted_lists(self):
        # Each value needs its own split, which used to exceed the recursion limit.
        values = list(range(1100))
        for _ in algorithms.quick_sort(values):
            pass
        self.assertEqual(values, list(range(1100)))


class FactTests(unittest.TestCase):
    def test_stable_algorithms_keep_equal_values_in_order(self):
        generator = random.Random(2)
        samples = [generator.choices(range(4), k=12) for _ in range(200)]
        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm.name):
                kept = True
                for sample in samples:
                    values = tag(sample)
                    expected = sorted(values)  # Python's own sort is stable.
                    for _ in algorithm.sort(values):
                        pass
                    kept = kept and all(a is b for a, b in zip(values, expected))
                self.assertEqual(kept, algorithm.stable)

    def test_only_merging_moves_values_through_a_second_list(self):
        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm.name):
                values = random.Random(3).sample(range(40), 40)
                moved = any(
                    step.action is Action.PLACE and step.first != step.second
                    for step in algorithm.sort(values)
                )
                self.assertEqual(not moved, algorithm.in_place)

    def test_operations_grow_as_stated(self):
        growths = {
            "O(n)": 4,
            "O(n log n)": 4 * 9 / 7,
            "O(n^1.5)": 4**1.5,
            "O(n²)": 16,
        }
        generator = random.Random(4)

        def ordered(length: int) -> list[int]:
            return list(range(length))

        def reverse(length: int) -> list[int]:
            return list(range(length, 0, -1))

        best = {"Quick Sort": lambda length: balance(ordered(length))}
        worst = {
            "Merge Sort": lambda length: generator.sample(range(length), length),
            "Quick Sort": ordered,
            "Shell Sort": interleave,
        }
        for algorithm in ALGORITHMS:
            name = algorithm.name
            cases = (
                ("average", algorithm.average, lambda n: generator.sample(range(n), n)),
                ("best", algorithm.best, best.get(name, ordered)),
                ("worst", algorithm.worst, worst.get(name, reverse)),
            )
            for case, stated, build in cases:
                with self.subTest(algorithm=name, case=case):
                    # From 128 to 512 values, operations grow by about this factor.
                    small, large = (
                        sum(sum(count(algorithm, build(length))) for _ in range(3))
                        for length in (128, 512)
                    )
                    growth = large / small
                    closest = min(growths, key=lambda key: abs(growths[key] - growth))
                    self.assertEqual(closest, stated, f"grew {growth:.2f} times")

    def test_known_operation_counts(self):
        length = 16
        pairs = length * (length - 1) // 2
        ordered, reverse = list(range(length)), list(range(length, 0, -1))
        expected = {
            "Bubble Sort": ((length - 1, 0), (pairs, 2 * pairs)),
            "Insertion Sort": ((length - 1, 0), (pairs, pairs + length - 1)),
            "Selection Sort": ((pairs, 0), (pairs, length)),
            "Merge Sort": ((32, 64), (32, 64)),
            "Quick Sort": ((pairs, 0), (pairs, length)),
        }
        for algorithm in ALGORITHMS:
            if algorithm.name in expected:
                with self.subTest(algorithm=algorithm.name):
                    counts = count(algorithm, ordered), count(algorithm, reverse)
                    self.assertEqual(counts, expected[algorithm.name])


if __name__ == "__main__":
    unittest.main()
