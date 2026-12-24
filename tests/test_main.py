import unittest
from unittest.mock import Mock, patch

import pygame
import support  # noqa: F401 - Prepares the import path and the display.

import main
from algorithms import ALGORITHMS
from drawing import SIZE, Drawing


class MainTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.quit)
        generate = patch("main.generate_list", side_effect=lambda *_, **__: [3, 2, 1])
        generate.start()
        self.addCleanup(generate.stop)
        self.app = main.App()
        self.drawing = Drawing(pygame.Surface(SIZE))

    @property
    def lane(self):
        return self.app.playback.lanes[0]

    def press(self, *keys, **attributes):
        for key in keys:
            down = pygame.event.Event(pygame.KEYDOWN, key=key, **attributes)
            self.app.handle(down, self.drawing)
            self.app.handle(pygame.event.Event(pygame.KEYUP, key=key), self.drawing)

    def click(self, command):
        self.drawing.draw(self.app.view)
        for control in self.drawing.controls:
            if control.command == command:
                self.send_mouse(pygame.MOUSEBUTTONDOWN, control.rect.center)
                return
        self.fail(f"{command} is not available")

    def send_mouse(self, kind, position):
        event = pygame.event.Event(kind, pos=position, button=1)
        self.app.handle(event, self.drawing)

    def test_window_draws_until_it_is_closed(self):
        frames = iter(
            [
                [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
                [],
                [],
                [pygame.event.Event(pygame.QUIT)],
            ]
        )
        drawn = []
        draw = Drawing.draw

        def record(drawing, view):
            draw(drawing, view)
            drawn.append(view.playback.playing)

        with (
            patch.object(Drawing, "draw", record),
            patch("pygame.event.get", lambda: next(frames)),
        ):
            main.main()
        self.assertEqual(drawn, [False, True, True, True])

    def test_every_control_has_a_working_key(self):
        self.drawing.draw(self.app.view)
        commands = {control.command for control in self.drawing.controls}
        commands |= {"back", "restart"}
        self.assertEqual(commands, set(main.KEYS.values()))
        self.app.speed = 60
        for key in main.KEYS:
            self.press(key)
            self.drawing.draw(self.app.view)

    def test_every_available_button_works(self):
        self.press(pygame.K_RIGHT)
        self.drawing.draw(self.app.view)
        for command in [control.command for control in self.drawing.controls]:
            self.click(command)
            self.press(pygame.K_RIGHT)

    def test_space_pauses_and_new_list_resets(self):
        self.press(pygame.K_SPACE)
        self.app.playback.update(0.05, 60)
        self.press(pygame.K_SPACE)
        self.assertFalse(self.app.playback.playing)
        self.assertEqual(self.lane.values, [2, 3, 1])
        self.press(pygame.K_r)
        self.assertEqual((self.lane.values, self.lane.index), ([3, 2, 1], 0))

    def test_changing_the_algorithm_starts_over_on_the_same_list(self):
        self.press(pygame.K_SPACE)
        self.app.playback.update(0.05, 60)
        self.press(pygame.K_6)
        self.assertEqual(self.app.algorithm.name, "Quick Sort")
        self.assertEqual((self.lane.values, self.lane.index), ([3, 2, 1], 0))

    def test_comparing_adds_and_removes_algorithms(self):
        self.press(pygame.K_c)
        names = [lane.algorithm.name for lane in self.app.playback.lanes]
        self.assertEqual(
            names, ["Bubble Sort", "Insertion Sort", "Merge Sort", "Quick Sort"]
        )
        self.press(pygame.K_7, pygame.K_1)
        self.assertIs(self.app.playback.lanes[-1].algorithm, ALGORITHMS[6])
        self.assertEqual(self.lane.algorithm.name, "Insertion Sort")
        self.press(pygame.K_2, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_SPACE)
        self.assertEqual(self.app.playback.lanes, [])
        self.press(pygame.K_c)
        self.assertEqual(self.lane.algorithm.name, "Bubble Sort")

    def test_holding_a_key_repeats_only_steps(self):
        for key, expected in ((pygame.K_RIGHT, 3), (pygame.K_SPACE, 3)):
            for _ in range(3):
                event = pygame.event.Event(pygame.KEYDOWN, key=key)
                self.app.handle(event, self.drawing)
            self.assertEqual(self.lane.index, expected)
        self.assertTrue(self.app.playback.playing)

    def test_bars_slide_only_for_single_steps(self):
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
        self.app.handle(event, self.drawing)
        self.assertEqual(self.lane.motion, 0)
        self.app.handle(event, self.drawing)
        self.assertEqual(self.lane.motion, 1)

    def test_high_density_windows_draw_every_pixel(self):
        surface = pygame.Surface((SIZE[0] * 2, SIZE[1] * 2))
        window = Mock(size=SIZE, get_surface=lambda: surface)
        self.assertEqual(main.get_target(window), (surface, 2))

    def test_system_shortcuts_are_left_alone(self):
        self.press(pygame.K_c, mod=pygame.KMOD_LMETA)
        self.press(pygame.K_c, mod=pygame.KMOD_LCTRL)
        self.assertFalse(self.app.comparing)

    def test_dragging_the_timeline_moves_through_the_sort(self):
        self.drawing.draw(self.app.view)
        timeline = self.drawing.timeline
        self.press(pygame.K_SPACE)
        self.send_mouse(pygame.MOUSEBUTTONDOWN, (timeline.right - 1, timeline.centery))
        self.assertTrue(self.app.playback.finished)
        self.send_mouse(pygame.MOUSEMOTION, (timeline.x - 50, 0))
        self.assertEqual(self.lane.index, 0)
        self.send_mouse(pygame.MOUSEBUTTONUP, (0, 0))
        self.send_mouse(pygame.MOUSEMOTION, timeline.center)
        self.assertEqual(self.lane.index, 0)

    def test_the_whole_timeline_knob_can_be_grabbed(self):
        self.drawing.draw(self.app.view)
        timeline = self.drawing.timeline
        for position in (timeline.x - 7, timeline.right + 7):
            self.send_mouse(pygame.MOUSEBUTTONDOWN, (position, timeline.centery))
            self.assertTrue(self.app.dragging)
            self.send_mouse(pygame.MOUSEBUTTONUP, (0, 0))

    def test_sizes_stop_at_either_end(self):
        self.press(*[pygame.K_RIGHTBRACKET] * 9)
        self.assertEqual(self.app.size, 200)
        self.press(*[pygame.K_LEFTBRACKET] * 9)
        self.assertEqual(self.app.size, 10)


if __name__ == "__main__":
    unittest.main()
