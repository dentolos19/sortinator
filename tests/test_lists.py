import unittest

import support  # noqa: F401 - Prepares the import path and the display.

from lists import ORDERS, SIZES, generate_list


class ListTests(unittest.TestCase):
    def test_generated_list_has_the_requested_length_and_range(self):
        values = generate_list(500, 1, 3)
        self.assertEqual(len(values), 500)
        self.assertEqual(set(values), {1, 2, 3})

    def test_every_order_works_for_every_size(self):
        for order in ORDERS:
            for size in (0, 1, *SIZES):
                with self.subTest(order=order, size=size):
                    self.assertEqual(len(generate_list(size, order=order)), size)

    def test_orders_match_their_names(self):
        values = generate_list(100, order="Sorted")
        self.assertEqual(values, sorted(values))
        values = generate_list(100, order="Reversed")
        self.assertEqual(values, sorted(values, reverse=True))
        self.assertLessEqual(len(set(generate_list(100, order="Few different"))), 4)
        values = generate_list(100, order="Nearly sorted")
        moved = sum(a != b for a, b in zip(values, sorted(values)))
        self.assertLessEqual(moved, 20)


if __name__ == "__main__":
    unittest.main()
