from bisect import bisect_left, bisect_right
from collections.abc import Iterable

from algorithms import Action, Algorithm, Step

SPEEDS = (1, 2, 5, 10, 30, 60, 120, 300, 600, 1200, 3000)  # operations per second
MOTION_SECONDS = 0.2  # how long bars take to slide when there is time to see it
MOTION_SPEED = 5  # fastest speed at which bars slide


class Lane:
    """One algorithm's recorded steps on its own copy of the list.

    The steps are applied and undone in place, so any point of the sort can be shown.
    """

    def __init__(self, algorithm: Algorithm, values: list[int]):
        self.algorithm = algorithm
        self.values = values.copy()
        self.index = 0  # number of steps applied
        self.motion = 1.0  # how far the last step's bars have slid, up to 1
        self.undone: Step | None = None  # the step that was just taken back, if any
        self.comparisons = 0
        self.swaps = 0
        self.writes = 0
        self.total = 0  # operations needed for the whole sort
        self._steps: list[Step] = []
        self._starts: list[int] = []  # operations done before each step
        self._settled: dict[int, int] = {}  # position to the step that settled it

        for step in algorithm.sort(values.copy()):
            if step.action is Action.SETTLE:
                for position in step.settled:
                    self._settled.setdefault(position, len(self._steps))
            else:
                self._steps.append(step)
                self._starts.append(self.total)
                self.total += step.action.cost

    @property
    def finished(self) -> bool:
        return self.index == len(self._steps)

    @property
    def operations(self) -> int:
        return self.comparisons + self.writes

    @property
    def step(self) -> Step | None:
        """The step that was just applied, if any."""
        return self._steps[self.index - 1] if self.index else None

    @property
    def next_start(self) -> int | None:
        return None if self.finished else self._starts[self.index]

    @property
    def previous_start(self) -> int | None:
        return self._starts[self.index - 1] if self.index else None

    def is_settled(self, position: int) -> bool:
        return self.finished or self._settled[position] <= self.index

    def move_to(self, operations: float) -> bool:
        """Apply or undo steps until the given operation, and report if any were."""
        index = bisect_left(self._starts, operations)
        moved = index != self.index

        while self.index < index:
            self._count(self._steps[self.index], 1)
            self._apply(self._steps[self.index])
            self.index += 1
            self.undone = None
        while self.index > index:
            self.index -= 1
            self._count(self._steps[self.index], -1)
            self._undo(self._steps[self.index])
            self.undone = self._steps[self.index]

        return moved

    def origin(self, position: int) -> int:
        """Where the bar at a position was before the last step, or before taking it back."""
        step = self.undone or self.step
        if step is None or step.action is Action.COMPARE:
            return position
        if step.action is not Action.PLACE:
            ends = {step.first: step.second, step.second: step.first}
            return ends.get(position, position)

        # The placed value jumps from one end to the other, and the rest move along.
        start, end = step.second, step.first
        if self.undone:
            start, end = end, start
        if position == end:
            return start
        if min(start, end) <= position <= max(start, end):
            return position + (1 if end > start else -1)
        return position

    def _count(self, step: Step, direction: int) -> None:
        self.comparisons += step.action.comparisons * direction
        self.swaps += step.action.swaps * direction
        self.writes += step.action.writes * direction

    def _apply(self, step: Step) -> None:
        if step.action is Action.PLACE:
            self.values.insert(step.first, self.values.pop(step.second))
        elif step.action is not Action.COMPARE:
            self._exchange(step)

    def _undo(self, step: Step) -> None:
        if step.action is Action.PLACE:
            self.values.insert(step.second, self.values.pop(step.first))
        elif step.action is not Action.COMPARE:
            self._exchange(step)

    def _exchange(self, step: Step) -> None:
        first, second = step.first, step.second
        values = self.values
        values[first], values[second] = values[second], values[first]


class Playback:
    """Plays one or more algorithms on the same list.

    Every lane gets the same number of operations, where one comparison or one write is one operation, so lanes can be compared at any moment.
    """

    def __init__(self, algorithms: Iterable[Algorithm], values: list[int]):
        self.lanes = [Lane(algorithm, values) for algorithm in algorithms]
        self.playing = False
        self.position = 0.0  # operations given to every lane
        self.total = max((lane.total for lane in self.lanes), default=0)
        self._motion_seconds = MOTION_SECONDS

    @property
    def finished(self) -> bool:
        return all(lane.finished for lane in self.lanes)

    @property
    def started(self) -> bool:
        return any(lane.index for lane in self.lanes)

    @property
    def operations(self) -> int:
        """Operations done by the lane that has done the most."""
        return max((lane.operations for lane in self.lanes), default=0)

    def place(self, lane: Lane) -> int:
        """A lane's place by operations needed, where equal lanes share a place."""
        return 1 + sum(other.total < lane.total for other in self.lanes)

    def toggle(self) -> None:
        if self.playing:
            self.playing = False
        elif self.lanes:
            if self.finished:
                self.seek(0)
            self.playing = True

    def update(self, seconds: float, speed: int) -> bool:
        """Move time forward and report if anything on screen changed."""
        changed = False
        for lane in self.lanes:
            changed = changed or lane.motion < 1
            lane.motion = min(lane.motion + seconds / self._motion_seconds, 1)

        if self.playing:
            changed = True
            self.position = min(self.position + seconds * speed, self.total)
            self._motion_seconds = min(MOTION_SECONDS, 0.6 / speed)
            self._move(slides=speed <= MOTION_SPEED)
            if self.finished:
                self.playing = False

        return changed

    def seek(self, position: float, slides: bool = False) -> None:
        self.playing = False
        self.position = min(max(position, 0), self.total)
        self._move(slides)

    def step_forward(self, slides: bool = True) -> None:
        starts = [lane.next_start for lane in self.lanes if lane.next_start is not None]
        self.playing = False
        if starts:
            self._motion_seconds = MOTION_SECONDS
            self.seek(min(starts) + 1, slides)

    def step_back(self, slides: bool = True) -> None:
        starts = [
            lane.previous_start
            for lane in self.lanes
            if lane.previous_start is not None
        ]
        self.playing = False
        if starts:
            self._motion_seconds = MOTION_SECONDS
            self.seek(max(starts), slides)

    def _move(self, slides: bool) -> None:
        for lane in self.lanes:
            if lane.move_to(self.position):
                lane.motion = 0.0 if slides else 1.0


def change_speed(speed: int, direction: int) -> int:
    """The next faster or slower speed, or the same one at either end."""
    if direction > 0:
        index = min(bisect_right(SPEEDS, speed), len(SPEEDS) - 1)
    else:
        index = max(bisect_left(SPEEDS, speed) - 1, 0)
    return SPEEDS[index]
