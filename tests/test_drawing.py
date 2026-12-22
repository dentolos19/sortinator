import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import pygame

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


class DrawingTests(unittest.TestCase):
    def test_draw_empty_list(self):
        pygame.font.init()
        from drawing import Drawing

        with patch.object(pygame.display, "set_mode", pygame.Surface):
            drawing = Drawing(400, 300)
        drawing.set_list([1, 2])
        drawing.set_list([])
        drawing.draw_list({})
        self.assertEqual(drawing.list, [])
        drawing.set_list([3])
        drawing.draw_list({})
