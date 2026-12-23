import unittest

import pygame
import support  # noqa: F401 - Prepares the import path and the display.

import colors
from drawing import Drawing


class DrawingTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.quit)
        self.drawing = Drawing(400, 300)
        self.drawing.window.fill(colors.WHITE)

    def get_color(self, x, y):
        return tuple(self.drawing.window.get_at((x, y)))[:3]

    def test_empty_list_draws_nothing(self):
        for values in ([], [1, 2], []):
            self.drawing.set_list(values)
        self.drawing.draw_list()
        colored = pygame.mask.from_threshold(
            self.drawing.window, colors.WHITE, (1, 1, 1)
        )
        self.assertEqual(colored.count(), 400 * 300)

    def test_bars_scale_between_the_padding(self):
        self.drawing.set_list([1, 2, 3])
        self.drawing.draw_list({1: colors.GREEN})
        self.assertEqual(self.get_color(60, 290), colors.BLACK)
        self.assertEqual(self.get_color(200, 290), colors.GREEN)
        self.assertEqual(self.get_color(340, 105), colors.BLACK)
        self.assertEqual(self.get_color(60, 200), colors.WHITE)
        self.assertEqual(self.get_color(340, 95), colors.WHITE)
        self.assertEqual(self.get_color(40, 290), colors.WHITE)

    def test_equal_values_draw_full_bars(self):
        self.drawing.set_list([5, 5])
        self.drawing.draw_list()
        self.assertEqual(self.get_color(100, 105), colors.BLACK)


if __name__ == "__main__":
    unittest.main()
