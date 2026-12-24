from __future__ import annotations

from collections.abc import Container
from typing import NamedTuple

import pygame

import colors
from algorithms import ALGORITHMS, Action, Algorithm, Step
from canvas import Canvas, Color
from lists import SIZES
from playback import SPEEDS, Lane, Playback

SIZE = (1120, 760)
MINIMUM_SIZE = (900, 640)
READABLE_SPEED = 2  # fastest speed at which each step's note can be read

MARGIN = 28
GAP = 8
CONTROL_HEIGHT = 44
KNOB_RADIUS = 8
SHORTEST_BAR = 3


class Control(NamedTuple):
    """An area of the window that runs a command when clicked."""

    rect: pygame.Rect
    command: str


class View(NamedTuple):
    """Everything the window shows."""

    playback: Playback
    algorithm: Algorithm
    chosen: tuple[Algorithm, ...]  # the algorithms being compared
    comparing: bool
    speed: int
    size: int
    order: str
    pointer: tuple[int, int] | None = None
    scrubbing: bool = False  # whether the timeline is being dragged


class Drawing:
    def __init__(self, surface: pygame.Surface, scale: float = 1):
        self.canvas = Canvas(surface, scale)
        self.controls: list[Control] = []
        self.timeline = pygame.Rect(0, 0, 0, 0)

    def draw(self, view: View) -> None:
        self.controls = []
        self.view = view
        self.canvas.surface.fill(colors.BACKGROUND)

        width, height = self.canvas.size
        content = pygame.Rect(MARGIN, 20, width - 2 * MARGIN, max(height - 40, 1))
        self._draw_tabs(content)
        list_row = pygame.Rect(
            content.x, content.bottom - CONTROL_HEIGHT, content.width, CONTROL_HEIGHT
        )
        play_row = list_row.move(0, -(CONTROL_HEIGHT + 12))
        self._draw_play_row(play_row)
        self._draw_list_row(list_row)

        top = content.y + CONTROL_HEIGHT + 20
        area = pygame.Rect(content.x, top, content.width, max(play_row.y - 20 - top, 1))
        if view.comparing:
            self._draw_comparison(area)
        else:
            self._draw_single(area)

    @property
    def timeline_area(self) -> pygame.Rect:
        """The timeline with room for its knob at either end."""
        return self.timeline.inflate(2 * KNOB_RADIUS, 0)

    # Controls

    def _button(
        self,
        rect: pygame.Rect,
        command: str,
        label: str = "",
        icon: str = "",
        key: str = "",
        enabled: bool = True,
        selected: bool = False,
        included: bool = False,
        outlined: bool = True,
    ) -> None:
        """Draw a button with an optional icon before and shortcut key after its label."""
        pointer = self.view.pointer
        hovered = enabled and pointer is not None and rect.collidepoint(pointer)
        color = colors.INK if enabled else colors.DISABLED

        if selected:
            fill = colors.MUTED if hovered else colors.INK
            self.canvas.box(fill, rect, 8)
            color = colors.WHITE
        elif included:
            fill = colors.HOVER if hovered else colors.TRACK
            self.canvas.box(fill, rect, 8)
            self.canvas.box(colors.INK, rect, 8, border=2)
        else:
            if hovered:
                self.canvas.box(colors.HOVER, rect, 8)
            if outlined:
                border = colors.INK if hovered else colors.TRACK
                self.canvas.box(border, rect, 8, border=1)

        is_arrow = key in ("Left", "Right", "Up", "Down")
        key_width = 0
        if key:
            key_width = (
                18 if is_arrow else max(self.canvas.measure(key, "key") + 10, 18)
            )
        widths = [
            16 if icon else 0,
            self.canvas.measure(label) if label else 0,
            key_width,
        ]
        used = [width for width in widths if width]
        x = rect.centerx - (sum(used) + GAP * (len(used) - 1)) // 2

        if icon:
            self._icon(icon, (x + 8, rect.centery), color)
            x += widths[0] + GAP
        if label:
            height = self.canvas.get_height("body")
            self.canvas.text(label, (x, rect.centery - height // 2), color=color)
            x += widths[1] + GAP
        if key:
            box = pygame.Rect(x, rect.centery - 9, key_width, 18)
            quiet = colors.WHITE if selected else colors.MUTED
            quiet = quiet if enabled else colors.DISABLED
            self.canvas.box(quiet, box, 4, border=1)
            if is_arrow:
                self._icon(key, box.center, quiet)
            else:
                height = self.canvas.get_height("key")
                self.canvas.text(
                    key,
                    (box.centerx, box.centery - height // 2),
                    "key",
                    quiet,
                    "center",
                )

        if enabled:
            self.controls.append(Control(rect, command))

    def _icon(self, name: str, center: tuple[int, int], color: Color) -> None:
        x, y = center
        rects: tuple[tuple[int, int, int, int], ...] = ()
        points: tuple[tuple[int, int], ...] = ()

        match name:
            case "play":
                points = ((x - 5, y - 7), (x - 5, y + 7), (x + 7, y))
            case "pause":
                rects = ((x - 6, y - 7, 4, 14), (x + 2, y - 7, 4, 14))
            case "forward":
                points = ((x - 7, y - 6), (x - 7, y + 6), (x + 3, y))
                rects = ((x + 4, y - 6, 3, 13),)
            case "back":
                points = ((x + 7, y - 6), (x + 7, y + 6), (x - 3, y))
                rects = ((x - 7, y - 6, 3, 13),)
            case "less":
                rects = ((x - 6, y - 1, 12, 2),)
            case "more":
                rects = ((x - 6, y - 1, 12, 2), (x - 1, y - 6, 2, 12))
            case "Left":
                points = ((x + 2, y - 4), (x + 2, y + 4), (x - 3, y))
            case "Right":
                points = ((x - 2, y - 4), (x - 2, y + 4), (x + 3, y))
            case "Up":
                points = ((x - 4, y + 2), (x + 4, y + 2), (x, y - 3))
            case "Down":
                points = ((x - 4, y - 2), (x + 4, y - 2), (x, y + 3))

        for rect in rects:
            self.canvas.box(color, pygame.Rect(rect))
        if points:
            self.canvas.polygon(color, points)

    def _draw_tabs(self, content: pygame.Rect) -> None:
        view = self.view
        compare_width = 116
        available = content.width - compare_width - 16
        labels = [algorithm.name.removesuffix(" Sort") for algorithm in ALGORITHMS]
        spacing = 4
        used = sum(self.canvas.measure(label) + GAP + 18 + spacing for label in labels)
        padding = min((available - used) // len(labels), 28)

        x = content.x
        for index, (label, algorithm) in enumerate(zip(labels, ALGORITHMS)):
            rect = pygame.Rect(
                x,
                content.y,
                self.canvas.measure(label) + GAP + 18 + padding,
                CONTROL_HEIGHT,
            )
            self._button(
                rect,
                f"algorithm {index}",
                label,
                key=str(index + 1),
                selected=not view.comparing and algorithm is view.algorithm,
                included=view.comparing and algorithm in view.chosen,
                outlined=view.comparing,
            )
            x = rect.right + spacing

        rect = pygame.Rect(
            content.right - compare_width, content.y, compare_width, CONTROL_HEIGHT
        )
        self._button(rect, "compare", "Compare", key="C", selected=view.comparing)

    def _draw_play_row(self, row: pygame.Rect) -> None:
        playback = self.view.playback
        x = row.x

        if playback.playing:
            play = ("Pause", "pause")
        elif playback.finished and playback.started:
            play = ("Replay", "play")
        else:
            play = ("Resume" if playback.started else "Start", "play")

        buttons = (
            (152, "toggle", *play, "Space", bool(playback.lanes), True),
            (62, "back", "", "back", "Left", playback.started, False),
            (62, "forward", "", "forward", "Right", not playback.finished, False),
            (124, "restart", "Start over", "", "B", playback.started, False),
        )
        for width, command, label, icon, key, enabled, selected in buttons:
            rect = pygame.Rect(x, row.y, width, row.height)
            self._button(
                rect, command, label, icon, key, enabled, selected=selected and enabled
            )
            x = rect.right + GAP

        done = playback.operations
        total = f"{playback.total:,}"
        text = f"{done:,} of {total} operations"
        width = self.canvas.measure(f"{total} of {total} operations")
        height = self.canvas.get_height("body")
        self.canvas.text(
            text,
            (row.right, row.centery - height // 2),
            color=colors.MUTED,
            align="right",
        )

        x += 16
        self.timeline = pygame.Rect(
            x, row.y, max(row.right - width - 24 - x, 1), row.height
        )
        progress = done / playback.total if playback.total else 0
        self._draw_track(
            pygame.Rect(x, row.centery - 3, self.timeline.width, 6), progress
        )
        if playback.total:
            knob = (x + self.timeline.width * progress, row.centery)
            pointer = self.view.pointer
            active = self.view.scrubbing or (
                pointer is not None and self.timeline_area.collidepoint(pointer)
            )
            self.canvas.circle(colors.INK, knob, KNOB_RADIUS + (2 if active else 0))

    def _draw_track(self, rect: pygame.Rect, progress: float) -> None:
        self.canvas.box(colors.TRACK, rect, 3)
        filled = rect.copy()
        filled.width = round(rect.width * progress)
        if filled.width:
            self.canvas.box(colors.INK, filled, 3)

    def _draw_list_row(self, row: pygame.Rect) -> None:
        view = self.view
        rect = pygame.Rect(row.x, row.y, 116, row.height)
        self._button(rect, "shuffle", "New list", key="R")
        rect = pygame.Rect(rect.right + GAP, row.y, 200, row.height)
        self._button(rect, "order", f"Order: {view.order}", key="L")
        self._draw_stepper(
            rect.right + 24,
            row,
            "size",
            f"{view.size} values",
            96,
            ("[", "]"),
            view.size,
            SIZES,
        )
        self._draw_stepper(
            row.right - 264,
            row,
            "speed",
            f"{view.speed:,} operation{'' if view.speed == 1 else 's'}/s",
            148,
            ("Down", "Up"),
            view.speed,
            SPEEDS,
        )

    def _draw_stepper(
        self,
        x: int,
        row: pygame.Rect,
        command: str,
        label: str,
        label_width: int,
        keys: tuple[str, str],
        value: int,
        choices: tuple[int, ...],
    ) -> None:
        width = 2 * 58 + label_width
        less = pygame.Rect(x, row.y, 58, row.height)
        more = pygame.Rect(x + 58 + label_width, row.y, 58, row.height)
        self._button(
            less,
            f"{command} down",
            icon="less",
            key=keys[0],
            enabled=value > choices[0],
        )
        self._button(
            more, f"{command} up", icon="more", key=keys[1], enabled=value < choices[-1]
        )
        height = self.canvas.get_height("body")
        self.canvas.text(
            label,
            (x + width // 2, row.centery - height // 2),
            align="center",
        )

    # One algorithm

    def _draw_single(self, area: pygame.Rect) -> None:
        view = self.view
        lane = view.playback.lanes[0]
        algorithm = lane.algorithm

        self.canvas.text(algorithm.name, (area.x, area.y - 4), "title")
        self.canvas.text(algorithm.summary, (area.x, area.y + 36), color=colors.MUTED)
        x = area.x
        facts = (
            ("Average", algorithm.average),
            ("Best", algorithm.best),
            ("Worst", algorithm.worst),
            (
                "Stable",
                "Yes, equal values keep their order"
                if algorithm.stable
                else "No, equal values can change order",
            ),
            ("In place", "Yes" if algorithm.in_place else "No, uses a second list"),
        )
        for label, value in facts:
            x = (
                self.canvas.text(label, (x, area.y + 64), "label", colors.MUTED).right
                + 6
            )
            x = self.canvas.text(value, (x, area.y + 64), "label").right + 20

        x = area.right
        for label, value in (
            ("Writes", lane.writes),
            ("Swaps", lane.swaps),
            ("Comparisons", lane.comparisons),
        ):
            number = self.canvas.text(
                f"{value:,}", (x, area.y - 2), "number", align="right"
            )
            name = self.canvas.text(
                label, (x, area.y + 34), "label", colors.MUTED, align="right"
            )
            x = min(number.left, name.left, x - 64) - 24

        y = area.y + 100
        self._draw_legend(area.right, y, algorithm.marked_name)
        self.canvas.text(self._note(lane), (area.x, y))

        chart = pygame.Rect(
            area.x, y + 36, area.width, max(area.bottom - 54 - (y + 36), 1)
        )
        self.draw_bars(chart, lane, detailed=True)

    @property
    def _is_readable(self) -> bool:
        return not self.view.playback.playing or self.view.speed <= READABLE_SPEED

    def _note(self, lane: Lane) -> str:
        """What the current step does, or what to do next."""
        if lane.finished:
            if not lane.writes:
                return f"Already in order, after {lane.comparisons:,} comparisons."
            return f"Sorted with {lane.comparisons:,} comparisons and {lane.writes:,} writes."
        if not self._is_readable:
            return "Pause to read what each step does."
        if lane.step is None:
            return "Press Space to start, or the right arrow to take one step."
        return lane.step.note

    def _draw_legend(self, right: int, y: int, marked_name: str) -> None:
        """Draw the legend from right to left, with the shape under each kind of bar."""
        entries = [
            ("In its final place", colors.SETTLED, ""),
            ("Moved", colors.MOVED, "moved"),
            ("Compared", colors.COMPARED, "compared"),
        ]
        if marked_name:
            entries.insert(1, (marked_name, colors.MARKED, "marked"))

        for label, color, shape in entries:
            rect = self.canvas.text(
                label, (right, y + 1), "label", colors.MUTED, "right"
            )
            swatch = pygame.Rect(rect.left - 18, y + 1, 12, 12)
            self._draw_bar(swatch, color, 3)
            if shape:
                self._draw_marker(shape, (swatch.centerx, swatch.bottom + 2), 10)
            else:
                line = pygame.Rect(swatch.x - 2, swatch.bottom + 2, 16, 3)
                self.canvas.box(color, line)
            right = swatch.left - 20

    # Several algorithms

    def _draw_comparison(self, area: pygame.Rect) -> None:
        playback = self.view.playback
        self.canvas.text("Compare", (area.x, area.y - 4), "title")
        has_result = playback.finished and playback.started
        note_color = colors.INK if has_result else colors.MUTED
        self.canvas.text(
            self._comparison_note(), (area.x, area.y + 36), color=note_color
        )
        self._draw_legend(area.right, area.y + 6, "Key value")

        grid = pygame.Rect(area.x, area.y + 76, area.width, max(area.height - 76, 1))
        count = len(playback.lanes)
        if not count:
            self.canvas.text(
                "Pick algorithms at the top to compare them.",
                grid.center,
                align="center",
            )
            return

        columns = {1: 1, 2: 2, 3: 3, 4: 2, 5: 3, 6: 3}.get(count, 4)
        rows = -(-count // columns)
        width = (grid.width - 32 * (columns - 1)) // columns
        height = (grid.height - 20 * (rows - 1)) // rows
        for index, lane in enumerate(playback.lanes):
            panel = pygame.Rect(
                grid.x + (index % columns) * (width + 32),
                grid.y + (index // columns) * (height + 20),
                width,
                max(height, 1),
            )
            self._draw_panel(panel, lane)

    def _comparison_note(self) -> str:
        """What the comparison shows, or its result."""
        lanes = self.view.playback.lanes
        totals = [lane.total for lane in lanes]
        if self.view.playback.finished and len(set(totals)) > 1:
            least, most = min(totals), max(totals)
            names = {
                total: " and ".join(
                    lane.algorithm.name for lane in lanes if lane.total == total
                )
                for total in (least, most)
            }
            return f"Least work: {names[least]} with {least:,} operations. Most: {names[most]} with {most:,}."
        return "Same list, same number of comparisons and writes. The line under each chart shows its total work."

    def _draw_panel(self, panel: pygame.Rect, lane: Lane) -> None:
        playback = self.view.playback
        name = self.canvas.text(lane.algorithm.name, panel.topleft, "heading")
        count = f"{lane.operations:,}"
        if lane.finished:
            place = playback.place(lane)
            suffix = {1: "st", 2: "nd", 3: "rd"}.get(place, "th")
            count = f"{place}{suffix}, {count}"
        if (
            self.canvas.measure(f"{count} operations", "label")
            < panel.right - name.right - GAP
        ):
            count += " operations"
        self.canvas.text(
            count,
            (panel.right, panel.y + 2),
            "label",
            colors.INK if lane.finished else colors.MUTED,
            "right",
        )

        # The track's length shows this lane's total next to the longest one.
        share = lane.total / playback.total if playback.total else 0
        track = pygame.Rect(
            panel.x, panel.bottom - 5, max(round(panel.width * share), 5), 5
        )
        done = lane.operations / lane.total if lane.total else 1
        self._draw_track(track, done)

        chart = pygame.Rect(
            panel.x, panel.y + 32, panel.width, max(panel.height - 32 - 28, 1)
        )
        self.draw_bars(chart, lane)

    # Bars

    def draw_bars(self, chart: pygame.Rect, lane: Lane, detailed: bool = False) -> None:
        """Draw a lane's list with its current step, standing on the bottom of the chart."""
        values = lane.values
        if not values:
            return

        # The last step stays visible until its bars have slid into place.
        step = None if lane.finished and lane.motion == 1 else lane.step
        snap = self.canvas.snap
        lowest, highest = min(values), max(values)
        pitch = chart.width / len(values)
        gap = 3 if pitch >= 12 else 1 if pitch >= 3 else 0
        height = max(chart.height - (22 if detailed else 0), 1)
        radius = 3 if pitch >= 14 else 2 if pitch >= 8 else 0
        unit = height / (highest - lowest + 1)
        kinds = self._kinds(step)
        labeled = self._get_labeled(len(values), pitch, kinds) if detailed else ()
        labels: list[pygame.Rect] = []

        # Highlighted bars come last so that sliding ones pass in front.
        for index in sorted(range(len(values)), key=lambda index: index in kinds):
            offset = lane.origin(index) - index
            left = chart.x + snap((index + offset * (1 - _ease(lane.motion))) * pitch)
            width = max(
                snap((index + 1) * pitch) - snap(index * pitch) - gap,
                1 / self.canvas.scale,
            )
            bar_height = max(snap((values[index] - lowest + 1) * unit), SHORTEST_BAR)
            bar = pygame.FRect(left, chart.bottom - bar_height, width, bar_height)
            kind = kinds.get(index)
            settled = lane.is_settled(index)
            self._draw_bar(bar, _color(kind, settled), radius)

            if settled:
                line = pygame.FRect(left, chart.bottom + 3, width + gap, 3)
                self.canvas.box(colors.SETTLED, line)
            if kind:
                size = min(max(int(width), 6), 12)
                self._draw_marker(kind, (bar.centerx, chart.bottom + 8), size)
            if index in labeled:
                text = str(values[index])
                label = pygame.Rect(0, 0, self.canvas.measure(text, "label"), 18)
                label.midtop = round(bar.centerx), round(bar.y) - 20
                if label.collidelist(labels) == -1:
                    color = colors.INK if kind else colors.MUTED
                    self.canvas.text(text, label.topleft, "label", color)
                    labels.append(label)

        if detailed and step and step.area:
            self._draw_area(chart, step, pitch, gap)

    def _get_labeled(
        self, count: int, pitch: float, kinds: dict[int, str]
    ) -> Container[int]:
        """The positions that show their values: all with room, or the highlighted ones."""
        if pitch >= self.canvas.measure("100", "label") + 6:
            return range(count)
        if self._is_readable and pitch >= self.canvas.measure("00", "label") + 2:
            return kinds
        return ()

    def _draw_area(
        self, chart: pygame.Rect, step: Step, pitch: float, gap: int
    ) -> None:
        """Draw a bracket under the part of the list being worked on, and name it."""
        left = chart.x + round(step.area.start * pitch)
        right = chart.x + round(step.area.stop * pitch) - gap
        y = chart.bottom + 28
        self.canvas.box(colors.MUTED, pygame.Rect(left, y, right - left, 2))
        for x in (left, right - 2):
            self.canvas.box(colors.MUTED, pygame.Rect(x, y - 4, 2, 5))
        # The label follows the area only when it moves slowly enough to read.
        if self._is_readable:
            left = min(left, chart.right - self.canvas.measure(step.area_name, "label"))
        else:
            left = chart.x
        self.canvas.text(step.area_name, (left, y + 6), "label", colors.MUTED)

    def _kinds(self, step: Step | None) -> dict[int, str]:
        """The highlighted positions, where a marked value keeps its own color."""
        if step is None:
            return {}
        kind = "compared" if step.action is Action.COMPARE else "moved"
        kinds = {step.first: kind}
        if step.action is not Action.PLACE:
            kinds[step.second] = kind
        if step.marked is not None:
            kinds[step.marked] = "marked"
        return kinds

    def _draw_bar(
        self, bar: pygame.Rect | pygame.FRect, color: Color, radius: int
    ) -> None:
        self.canvas.box(color, bar, radius, round_bottom=False)
        # Yellow is too light on its own, so an outline keeps its edge clear.
        if color == colors.COMPARED and bar.width >= 5:
            width = 2 if bar.width >= 12 else 1
            self.canvas.box(colors.INK, bar, radius, width, round_bottom=False)

    def _draw_marker(self, kind: str, top: tuple[float, float], size: int) -> None:
        """Draw a shape per kind, so the kinds differ without their colors."""
        x, y = top
        half = size // 2
        triangle = ((x, y), (x - half, y + size), (x + half, y + size))
        diamond = ((x, y), (x + half, y + half), (x, y + size), (x - half, y + half))
        match kind:
            case "compared":
                self.canvas.polygon(colors.COMPARED, triangle, colors.INK)
            case "moved":
                self.canvas.polygon(colors.MOVED, triangle)
            case "marked":
                self.canvas.polygon(colors.MARKED, diamond)


def _color(kind: str | None, settled: bool) -> Color:
    if kind is None:
        return colors.SETTLED if settled else colors.BAR
    return {
        "compared": colors.COMPARED,
        "marked": colors.MARKED,
        "moved": colors.MOVED,
    }[kind]


def _ease(progress: float) -> float:
    return 1 - (1 - progress) ** 3
