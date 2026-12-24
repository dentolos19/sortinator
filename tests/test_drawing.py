import itertools
import unittest
from unittest.mock import patch

import pygame
import support  # noqa: F401 - Prepares the import path and the display.

import colors
from algorithms import ALGORITHMS
from canvas import Canvas
from drawing import MINIMUM_SIZE, SIZE, Drawing, View
from lists import ORDERS
from playback import Lane, Playback


class DrawingTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.quit)
        self.drawing = Drawing(pygame.Surface(SIZE))
        self.drawing.canvas.surface.fill(colors.BACKGROUND)
        self.chart = pygame.Rect(50, 100, 300, 200)

    def get_color(self, x, y):
        return tuple(self.drawing.canvas.surface.get_at((x, y)))[:3]

    def get_view(self, algorithms=ALGORITHMS[:1], values=(3, 1, 2), **changes):
        view = View(
            Playback(algorithms, list(values)),
            ALGORITHMS[0],
            tuple(algorithms),
            False,
            60,
            50,
            ORDERS[0],
        )
        return view._replace(**changes)

    def test_empty_list_draws_nothing(self):
        self.drawing.draw_bars(self.chart, Lane(ALGORITHMS[0], []))
        blank = pygame.mask.from_threshold(
            self.drawing.canvas.surface, colors.BACKGROUND, (1, 1, 1)
        )
        self.assertEqual(blank.count(), SIZE[0] * SIZE[1])
        self.drawing.draw(self.get_view(values=()))

    def test_bars_scale_inside_the_chart(self):
        self.drawing.draw_bars(self.chart, Lane(ALGORITHMS[0], [1, 3, 2]))
        self.assertEqual(self.get_color(100, 290), colors.BAR)
        self.assertEqual(self.get_color(200, 105), colors.BAR)
        self.assertEqual(self.get_color(100, 200), colors.BACKGROUND)
        self.assertEqual(self.get_color(200, 95), colors.BACKGROUND)
        self.assertEqual(self.get_color(40, 290), colors.BACKGROUND)
        self.assertEqual(self.get_color(200, 305), colors.BACKGROUND)

    def test_equal_values_draw_full_bars(self):
        self.drawing.draw_bars(self.chart, Lane(ALGORITHMS[0], [5, 5]))
        self.assertEqual(self.get_color(100, 105), colors.BAR)

    def test_steps_color_the_bars_they_touch(self):
        lane = Lane(ALGORITHMS[0], [3, 2, 1])
        expected = (
            (1, [colors.COMPARED, colors.COMPARED, colors.BAR]),
            (2, [colors.MOVED, colors.MOVED, colors.BAR]),
            (lane.total, [colors.SETTLED] * 3),
        )
        for operations, bars in expected:
            lane.move_to(operations)
            self.drawing.canvas.surface.fill(colors.BACKGROUND)
            self.drawing.draw_bars(self.chart, lane)
            drawn = [self.get_color(x, 290) for x in (100, 200, 300)]
            self.assertEqual(drawn, bars)

    def test_a_marked_value_keeps_its_color(self):
        lane = Lane(ALGORITHMS[5], [3, 1, 2])
        lane.move_to(1)
        self.drawing.draw_bars(self.chart, lane)
        drawn = [self.get_color(x, 290) for x in (100, 200, 300)]
        self.assertEqual(drawn, [colors.COMPARED, colors.BAR, colors.MARKED])

    def test_moving_bars_start_where_they_came_from(self):
        lane = Lane(ALGORITHMS[0], [3, 1])
        lane.move_to(2)
        for motion, tallest, color in (
            (0, 125, colors.MOVED),
            (1, 275, colors.SETTLED),
        ):
            lane.motion = motion
            self.drawing.canvas.surface.fill(colors.BACKGROUND)
            self.drawing.draw_bars(self.chart, lane)
            self.assertEqual(self.get_color(tallest, 150), color)
            self.assertEqual(self.get_color(400 - tallest, 150), colors.BACKGROUND)

    def test_taken_back_bars_slide_too(self):
        playback = Playback(ALGORITHMS[:1], [3, 1])
        lane = playback.lanes[0]
        playback.seek(2)
        playback.step_back()
        self.assertEqual((lane.values, lane.motion), ([3, 1], 0))
        self.drawing.draw_bars(self.chart, lane)
        self.assertEqual(self.get_color(275, 150), colors.COMPARED)
        self.assertEqual(self.get_color(125, 150), colors.BACKGROUND)

    def test_the_shortest_bar_is_solid(self):
        chart = pygame.Rect(50, 100, 60, 90)
        self.drawing.draw_bars(chart, Lane(ALGORITHMS[0], [0, 100]))
        for x in (50, 63, 76):
            self.assertEqual(self.get_color(x, chart.bottom - 1), colors.BAR)
        self.assertEqual(self.get_color(63, chart.bottom - 3), colors.BAR)

    def test_highlighted_bars_show_their_values_when_there_is_time_to_read(self):
        view = self.get_view(values=[*range(50, 0, -1)])
        view.playback.seek(1)
        self.assertLessEqual({"50", "49"}, self.get_texts(view))
        self.assertNotIn("48", self.get_texts(view))
        view.playback.playing = True
        self.assertFalse({"50", "49"} & self.get_texts(view))

    def get_texts(self, view):
        with patch.object(
            Canvas, "text", autospec=True, side_effect=Canvas.text
        ) as text:
            self.drawing.draw(view)
        return {call.args[1] for call in text.call_args_list}

    def test_high_density_keeps_the_layout(self):
        view = self.get_view()
        self.drawing.draw(view)
        controls, timeline = self.drawing.controls, self.drawing.timeline
        for scale in (1.5, 2):
            size = [round(length * scale) for length in SIZE]
            self.drawing.canvas.use(pygame.Surface(size), scale)
            self.drawing.draw(view)
            for before, after in zip(controls, self.drawing.controls, strict=True):
                self.assertEqual(before.command, after.command)
                # Text can be a point wider or narrower at another size.
                for a, b in zip(before.rect, after.rect):
                    self.assertAlmostEqual(a, b, delta=8)
            self.assertEqual(self.drawing.timeline.y, timeline.y)
            x, y = (round(length * scale) for length in controls[0].rect.midtop)
            self.assertEqual(self.get_color(x, y + 2), colors.INK)

    def test_controls_do_not_overlap_and_text_fits(self):
        for size, length in itertools.product(
            (MINIMUM_SIZE, SIZE, (1920, 1080)), (50, 200)
        ):
            values = [100] * 30 + [0] * (length - 30)
            for index, algorithm in enumerate(ALGORITHMS):
                for comparing in (False, True):
                    lanes = ALGORITHMS[: index + 1] if comparing else [algorithm]
                    view = self.get_view(
                        lanes,
                        values,
                        algorithm=algorithm,
                        chosen=tuple(lanes),
                        comparing=comparing,
                        speed=3000,
                        size=length,
                        order="Nearly sorted",
                    )
                    for share in (0, 0.5, 1):
                        view.playback.seek(round(share * view.playback.total))
                        with self.subTest(size=size, algorithm=algorithm, share=share):
                            self.check_layout(size, view)

    def check_layout(self, size, view):
        texts = []
        draw_text = Canvas.text

        def record(canvas, text, *args, **kwargs):
            rect = draw_text(canvas, text, *args, **kwargs)
            texts.append((text, rect))
            return rect

        self.drawing.canvas.use(pygame.Surface(size), 1)
        with patch.object(Canvas, "text", record):
            self.drawing.draw(view)

        window = pygame.Rect((0, 0), size)
        controls = [control.rect for control in self.drawing.controls]
        controls.append(self.drawing.timeline)
        for index, rect in enumerate(controls):
            self.assertTrue(window.contains(rect))
            self.assertGreaterEqual(min(rect.size), 44)
            self.assertEqual(rect.collidelist(controls[index + 1 :]), -1)
        for index, (text, rect) in enumerate(texts):
            self.assertTrue(window.contains(rect), text)
            for other, other_rect in texts[index + 1 :]:
                overlap = rect.clip(other_rect)
                # Line boxes may touch, since letters do not fill them.
                self.assertFalse(
                    overlap.width > 0 and overlap.height > 6, (text, other)
                )

    def test_an_empty_comparison_says_what_to_do(self):
        view = self.get_view((), comparing=True)
        self.check_layout(SIZE, view)
        commands = [control.command for control in self.drawing.controls]
        self.assertNotIn("toggle", commands)


if __name__ == "__main__":
    unittest.main()
