from __future__ import annotations

import math
from collections.abc import Sequence
from pathlib import Path

import pygame

import colors

ROOT = Path(__file__).resolve().parent.parent
FONTS = {
    "title": ("Bold", 28),
    "number": ("Bold", 24),
    "heading": ("Bold", 16),
    "body": ("Medium", 15),
    "label": ("Medium", 13),
    "key": ("Medium", 11),
}

type Color = tuple[int, int, int]
type Point = tuple[float, float]


class Canvas:
    """Draws smooth shapes and text on a surface.

    Positions and sizes are in points. On a high-density display a point covers several pixels, so everything keeps its size and gets sharper.
    """

    def __init__(self, surface: pygame.Surface, scale: float = 1):
        self.scale = 0.0
        self.use(surface, scale)

    def use(self, surface: pygame.Surface, scale: float) -> None:
        """Draw on another surface, with the given number of pixels per point."""
        self.surface = surface
        if scale != self.scale:
            self.scale = scale
            self._fonts = {
                name: pygame.font.Font(
                    ROOT / "assets" / "fonts" / f"NotoSans-{weight}.ttf",
                    round(size * scale),
                )
                for name, (weight, size) in FONTS.items()
            }

    @property
    def size(self) -> tuple[int, int]:
        width, height = self.surface.get_size()
        return int(width / self.scale), int(height / self.scale)

    def snap(self, value: float) -> float:
        """The nearest position that falls on a whole pixel."""
        return round(value * self.scale) / self.scale

    def measure(self, text: str, font: str = "body") -> int:
        return math.ceil(self._fonts[font].size(text)[0] / self.scale)

    def get_height(self, font: str) -> int:
        return math.ceil(self._fonts[font].get_height() / self.scale)

    def text(
        self,
        text: str,
        position: Point,
        font: str = "body",
        color: Color = colors.INK,
        align: str = "left",
    ) -> pygame.Rect:
        """Draw text with its top at the position, and return where it went."""
        rendered = self._fonts[font].render(text, True, color)
        width, height = self.measure(text, font), self.get_height(font)
        x, y = position
        left = {"left": x, "center": x - width // 2, "right": x - width}[align]
        self.surface.blit(rendered, self._to_pixels((left, y)))
        return pygame.Rect(left, y, width, height)

    def box(
        self,
        color: Color,
        rect: pygame.Rect | pygame.FRect,
        radius: float = 0,
        border: float = 0,
        round_bottom: bool = True,
    ) -> None:
        """Draw a filled or outlined box with smooth corners."""
        left, top = self._to_pixels(rect.topleft)
        right, bottom = self._to_pixels(rect.bottomright)
        width, height = right - left, bottom - top
        if width <= 0 or height <= 0:
            return

        radius = min(round(radius * self.scale), width // 2, height // 2)
        if not radius and not border:
            self.surface.fill(color, (left, top, width, height))
            return

        thickness = max(round(border * self.scale), 1) if border else 0
        base = radius if round_bottom else 0
        corners = [
            ("draw_top_left", (left + radius, top + radius)),
            ("draw_top_right", (right - 1 - radius, top + radius)),
        ]
        if round_bottom:
            corners += [
                ("draw_bottom_left", (left + radius, bottom - 1 - radius)),
                ("draw_bottom_right", (right - 1 - radius, bottom - 1 - radius)),
            ]
        if radius:
            for corner, center in corners:
                pygame.draw.aacircle(
                    self.surface, color, center, radius, thickness, **{corner: True}
                )

        side = thickness or radius
        self.surface.fill(
            color, (left + radius, top, width - 2 * radius, thickness or height)
        )
        for x in (left, right - side):
            self.surface.fill(color, (x, top + radius, side, height - radius - base))
        if thickness:
            self.surface.fill(
                color,
                (left + base, bottom - thickness, width - 2 * base, thickness),
            )

    def circle(self, color: Color, center: Point, radius: float) -> None:
        pygame.draw.aacircle(
            self.surface, color, self._to_pixels(center), round(radius * self.scale)
        )

    def polygon(
        self, color: Color, points: Sequence[Point], outline: Color | None = None
    ) -> None:
        pixels = [self._to_pixels(point) for point in points]
        pygame.draw.polygon(self.surface, color, pixels)
        pygame.draw.aalines(self.surface, outline or color, True, pixels)

    def _to_pixels(self, point: Point) -> tuple[int, int]:
        x, y = point
        return round(x * self.scale), round(y * self.scale)
