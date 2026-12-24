import random
import unittest

import support  # noqa: F401 - Prepares the import path and the display.

from algorithms import ALGORITHMS
from lists import ORDERS, generate_list
from playback import SPEEDS, Lane, Playback, change_speed

BUBBLE, INSERTION, SELECTION, HEAP, MERGE, QUICK, SHELL = ALGORITHMS


class LaneTests(unittest.TestCase):
    def test_every_moment_can_be_reached_from_either_side(self):
        values = random.Random(1).choices(range(9), k=12)
        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm.name):
                lane = Lane(algorithm, values)
                moments = []
                for operations in range(lane.total + 1):
                    lane.move_to(operations)
                    moments.append(self.get_state(lane))
                self.assertTrue(lane.finished)
                self.assertEqual(lane.values, sorted(values))
                self.assertEqual(lane.operations, lane.total)
                for operations in reversed(range(lane.total + 1)):
                    lane.move_to(operations)
                    self.assertEqual(self.get_state(lane), moments[operations])
                self.assertEqual(lane.values, values)

    def get_state(self, lane):
        settled = [lane.is_settled(index) for index in range(len(lane.values))]
        counts = lane.comparisons, lane.swaps, lane.writes
        return lane.values.copy(), settled, counts, lane.step

    def test_bars_slide_from_where_they_were(self):
        values = random.Random(3).sample(range(20), 20)
        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm.name):
                playback = Playback([algorithm], values)
                lane = playback.lanes[0]
                while not playback.finished:
                    self.check_origins(lane, playback.step_forward)
                while playback.started:
                    self.check_origins(lane, playback.step_back)

    def check_origins(self, lane, move):
        before = lane.values.copy()
        move()
        origins = [lane.origin(position) for position in range(len(before))]
        self.assertEqual([before[origin] for origin in origins], lane.values)
        self.assertEqual(lane.motion, 0)

    def test_final_places_are_shown_only_once_they_are_final(self):
        lane = Lane(BUBBLE, [3, 1, 2])
        self.assertEqual([lane.is_settled(index) for index in range(3)], [False] * 3)
        lane.move_to(6)
        self.assertEqual(lane.values, [1, 2, 3])
        self.assertEqual(
            [lane.is_settled(index) for index in range(3)], [False, False, True]
        )


class PlaybackTests(unittest.TestCase):
    def test_every_lane_gets_the_same_work(self):
        values = random.Random(2).sample(range(40), 40)
        playback = Playback(ALGORITHMS, values)
        playback.toggle()
        while playback.playing:
            playback.update(1 / 60, 60)
            for lane in playback.lanes:
                if not lane.finished:
                    # A swap is two writes, so it can run one operation ahead.
                    self.assertIn(lane.operations - playback.position, _between(0, 2))
        self.assertTrue(playback.finished)
        for lane in playback.lanes:
            self.assertEqual(lane.values, sorted(values))

    def test_pausing_keeps_the_place(self):
        playback = Playback([BUBBLE], [5, 4, 3, 2, 1])
        playback.toggle()
        playback.update(0.1, 60)
        playback.toggle()
        paused = playback.lanes[0].values.copy(), playback.position
        playback.update(1, 60)
        self.assertEqual((playback.lanes[0].values, playback.position), paused)
        playback.toggle()
        playback.update(0.05, 60)
        self.assertGreater(playback.position, paused[1])

    def test_starting_a_finished_sort_replays_it(self):
        playback = Playback([INSERTION], [2, 3, 1])
        playback.seek(playback.total)
        self.assertTrue(playback.finished)
        playback.toggle()
        self.assertTrue(playback.playing)
        self.assertEqual(playback.lanes[0].values, [2, 3, 1])

    def test_steps_move_one_step_each_way(self):
        playback = Playback([QUICK], [4, 1, 3, 2])
        lane = playback.lanes[0]
        indexes = []
        while not playback.finished:
            playback.step_forward()
            indexes.append(lane.index)
        self.assertEqual(indexes, list(range(1, len(indexes) + 1)))
        playback.step_forward()
        self.assertEqual(lane.index, indexes[-1])
        for index in reversed(range(len(indexes))):
            playback.step_back()
            self.assertEqual(lane.index, index)
        playback.step_back()
        self.assertEqual((lane.index, lane.values), (0, [4, 1, 3, 2]))

    def test_operations_match_the_counters_after_every_step(self):
        # A swap is two operations, so it used to end one short of the total.
        playback = Playback([SELECTION], [2, 1])
        lane = playback.lanes[0]
        while not playback.finished:
            playback.step_forward()
            self.assertEqual(playback.operations, lane.comparisons + lane.writes)
        self.assertEqual(playback.operations, playback.total)

    def test_only_the_lane_that_moved_slides(self):
        playback = Playback([BUBBLE, INSERTION], [2, 1])
        playback.step_forward()
        playback.step_forward()
        playback.update(1, 1)
        playback.step_forward()
        swapped, placed = playback.lanes
        self.assertEqual((swapped.motion, placed.motion), (1, 0))

    def test_sorted_lists_still_play(self):
        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm.name):
                playback = Playback([algorithm], [1, 2, 3])
                playback.toggle()
                self.assertTrue(playback.update(1 / 60, 60))
                self.assertTrue(playback.playing)
                self.assertIsNotNone(playback.lanes[0].step)

    def test_lists_without_work_finish_at_once(self):
        for lanes, values in ((ALGORITHMS, []), (ALGORITHMS, [1]), ([], [2, 1])):
            playback = Playback(lanes, values)
            self.assertEqual((playback.total, playback.finished), (0, True))
            playback.toggle()
            playback.update(1 / 60, 60)
            playback.step_forward()
            playback.step_back()
            self.assertFalse(playback.playing)

    def test_places_follow_the_work_and_allow_ties(self):
        playback = Playback([BUBBLE, SELECTION, INSERTION], [1, 2, 3, 4])
        places = [playback.place(lane) for lane in playback.lanes]
        self.assertEqual(places, [1, 3, 1])

    def test_any_sort_of_the_longest_list_can_finish_in_half_a_minute(self):
        for order in ORDERS:
            playback = Playback(ALGORITHMS, generate_list(200, order=order))
            self.assertLess(playback.total / SPEEDS[-1], 30)

    def test_speed_stops_at_either_end(self):
        speed = SPEEDS[0]
        for expected in (*SPEEDS[1:], SPEEDS[-1]):
            speed = change_speed(speed, 1)
            self.assertEqual(speed, expected)
        for expected in (*reversed(SPEEDS[:-1]), SPEEDS[0]):
            speed = change_speed(speed, -1)
            self.assertEqual(speed, expected)


class _between:
    """A range of floats that supports `in`, excluding the upper end."""

    def __init__(self, start, stop):
        self.start, self.stop = start, stop

    def __contains__(self, value):
        return self.start <= value < self.stop


if __name__ == "__main__":
    unittest.main()
