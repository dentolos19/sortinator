import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import algorithms


class SortingTests(unittest.TestCase):
    def test_every_step_preserves_values_and_sorts(self):
        sorters = (
            algorithms.bubble_sort,
            algorithms.heap_sort,
            algorithms.insertion_sort,
            algorithms.merge_sort,
            algorithms.quick_sort,
            algorithms.selection_sort,
            algorithms.shell_sort,
        )
        samples = ([], [1], [5, 2, 4, 1, 3], [3, 1, 3, 2, 1], [5, 4, 3, 2, 1])
        for sorter in sorters:
            for sample in samples:
                with self.subTest(sorter=sorter.__name__, sample=sample):
                    values = sample.copy()
                    for _ in sorter(values):
                        self.assertEqual(Counter(values), Counter(sample))
                    self.assertEqual(values, sorted(sample))


if __name__ == "__main__":
    unittest.main()
