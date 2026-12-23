import itertools
import math
import unittest

import support  # noqa: F401 - Prepares the import path and the display.

import colors

BARS = {
    "BAR": colors.BAR,
    "COMPARED": colors.COMPARED,
    "MARKED": colors.MARKED,
    "MOVED": colors.MOVED,
    "SETTLED": colors.SETTLED,
}
# How each kind of color blindness changes linear RGB, from Machado, Oliveira, and Fernandes (2009).
VISIONS = {
    "full color": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "tritanopia": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}


def to_linear(color):
    return [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in (value / 255 for value in color)
    ]


def multiply(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def to_oklab(linear):
    cones = multiply(
        (
            (0.4122214708, 0.5363325363, 0.0514459929),
            (0.2119034982, 0.6806995451, 0.1073969566),
            (0.0883024619, 0.2817188376, 0.6299787005),
        ),
        [min(max(value, 0), 1) for value in linear],
    )
    return multiply(
        (
            (0.2104542553, 0.7936177850, -0.0040720468),
            (1.9779984951, -2.4285922050, 0.4505937099),
            (0.0259040371, 0.7827717662, -0.8086757660),
        ),
        [value ** (1 / 3) for value in cones],
    )


def get_contrast(first, second):
    lights = sorted(
        sum(a * b for a, b in zip((0.2126, 0.7152, 0.0722), to_linear(color)))
        for color in (first, second)
    )
    return (lights[1] + 0.05) / (lights[0] + 0.05)


class ColorTests(unittest.TestCase):
    def test_bars_differ_for_every_kind_of_vision(self):
        for vision, matrix in VISIONS.items():
            for (first, a), (second, b) in itertools.combinations(BARS.items(), 2):
                with self.subTest(vision=vision, first=first, second=second):
                    distance = 100 * math.dist(
                        to_oklab(multiply(matrix, to_linear(a))),
                        to_oklab(multiply(matrix, to_linear(b))),
                    )
                    self.assertGreater(distance, 15 if vision == "full color" else 8)

    def test_bars_and_text_stand_out(self):
        for name, color in BARS.items():
            if name != "COMPARED":  # drawn with an `INK` outline instead
                with self.subTest(name=name):
                    contrast = get_contrast(color, colors.BACKGROUND)
                    self.assertGreaterEqual(contrast, 3)
        texts = (
            (colors.INK, colors.BACKGROUND),
            (colors.INK, colors.HOVER),
            (colors.INK, colors.TRACK),
            (colors.MUTED, colors.BACKGROUND),
            (colors.MUTED, colors.HOVER),
            (colors.MUTED, colors.TRACK),
            (colors.WHITE, colors.INK),
            (colors.WHITE, colors.MUTED),
        )
        for text, surface in texts:
            with self.subTest(text=text, surface=surface):
                self.assertGreaterEqual(get_contrast(text, surface), 4.5)


if __name__ == "__main__":
    unittest.main()
