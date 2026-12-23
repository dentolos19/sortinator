import unittest
from unittest.mock import patch

import pygame
import support  # noqa: F401 - Prepares the import path and the display.

import main
from drawing import Drawing


class MainTests(unittest.TestCase):
    def run_keys(self, *frames):
        """Run the app with the given keys pressed in each frame, and record what it draws."""
        drawn = []
        texts = []
        frames = iter(frames)

        def draw_list(drawing, color_blocks=None):
            drawn.append((drawing.list.copy(), color_blocks))

        def get_events():
            key = next(frames, pygame.K_ESCAPE)
            if key == pygame.K_ESCAPE:
                return [pygame.event.Event(pygame.QUIT)]
            return [pygame.event.Event(pygame.KEYDOWN, key=key)] if key else []

        with (
            patch.object(Drawing, "draw_list", draw_list),
            patch.object(Drawing, "draw_text", lambda _, text: texts.append(text)),
            patch("pygame.event.get", get_events),
            patch("main.generate_list", side_effect=lambda _: [3, 2, 1]),
        ):
            main.main()
        return drawn, texts

    def test_every_frame_draws_the_list_until_it_is_sorted(self):
        drawn, _ = self.run_keys(pygame.K_SPACE, *[None] * 6)
        self.assertEqual(len(drawn), 8)
        self.assertEqual(
            [bool(color_blocks) for _, color_blocks in drawn[1:4]], [True] * 3
        )
        self.assertEqual(drawn[-1], ([1, 2, 3], None))

    def test_space_pauses_and_new_list_resets(self):
        drawn, _ = self.run_keys(pygame.K_SPACE, pygame.K_SPACE, None, pygame.K_r, None)
        self.assertEqual(drawn[2], ([2, 3, 1], None))
        self.assertEqual(drawn[-1], ([3, 2, 1], None))

    def test_algorithm_changes_only_while_paused(self):
        _, texts = self.run_keys(pygame.K_6, pygame.K_SPACE, pygame.K_2, None)
        self.assertEqual(texts[0], "Current Algorithm: Bubble Sort")
        self.assertEqual(set(texts[1:]), {"Current Algorithm: Quick Sort"})

    def test_generated_list_has_the_requested_length_and_range(self):
        values = main.generate_list(500, 1, 3)
        self.assertEqual(len(values), 500)
        self.assertEqual(set(values), {1, 2, 3})


if __name__ == "__main__":
    unittest.main()
