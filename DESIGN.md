# Design System

## Framework

- The interface is a single resizable pygame-ce window titled `Sortinator` with [`icon.ico`](icon.ico) as its icon. It opens at 1120 × 760 and shrinks to 900 × 640.
- [`src/drawing.py`](src/drawing.py) lays out everything, including the controls, and [`src/canvas.py`](src/canvas.py) draws the shapes and text. There are no widgets or other UI libraries.
- Every size is in points. On a high-density display, a point covers several pixels, so text and edges stay sharp at the same size.
- `Drawing.draw` takes a `View` and only draws. It keeps the clickable areas in `controls` for [`src/main.py`](src/main.py) to use.

## Principles

- The bars are the product, so everything around them stays quiet and only the bars use bright colors.
- Color never carries meaning alone. Every kind of bar also has a shape or line under it, and the legend shows both.
- Text that changes too fast to read is not shown. Above 2 operations per second, step notes wait until the sort is paused.
- Bars slide to their new place only at 5 operations per second or slower, and for a single step either way. Holding a step key moves them at once.

## Colors

Colors are RGB tuples in [`src/colors.py`](src/colors.py), taken from the banner. The banner's bar and blue tones were pulled apart in lightness because color-blind people could not tell them apart.

| Token | Value | Use |
| --- | --- | --- |
| `BACKGROUND` | `(251, 248, 244)` | Window background |
| `TRACK` | `(228, 223, 230)` | Button borders, progress tracks, and algorithms picked for comparing |
| `HOVER` | `(239, 235, 238)` | Button under the pointer |
| `INK` | `(63, 58, 82)` | Text, the selected algorithm, the start button, and progress |
| `MUTED` | `(104, 96, 124)` | Labels and secondary text |
| `DISABLED` | `(163, 157, 173)` | Unavailable buttons |
| `WHITE` | `(255, 255, 255)` | Text on `INK` |

| Token | Value | Bar | Mark Under It |
| --- | --- | --- | --- |
| `BAR` | `(146, 138, 162)` | Not in its final place yet | None |
| `COMPARED` | `(255, 200, 87)` | Being compared, with an `INK` outline | Outlined triangle |
| `MOVED` | `(224, 82, 95)` | Just swapped or written | Solid triangle |
| `MARKED` | `(63, 58, 82)` | Pivot, smallest value so far, or held value | Diamond |
| `SETTLED` | `(29, 111, 149)` | In its final place | Line |

[`tests/test_colors.py`](tests/test_colors.py) checks that every pair of bar colors stays apart with full color vision, protanopia, deuteranopia, and tritanopia, and that text reaches a contrast of 4.5:1.

## Typography

[Noto Sans](https://fonts.google.com/noto/specimen/Noto+Sans), the banner's typeface, is bundled in [`assets/fonts`](assets/fonts) with its license, reduced to Latin characters. Its digits share one width, so counters do not shift.

| Name | Weight | Size | Use |
| --- | --- | --- | --- |
| `title` | Bold | 28 | Algorithm name |
| `number` | Bold | 24 | Counters |
| `heading` | Bold | 16 | Names while comparing |
| `body` | Medium | 15 | Notes, summaries, and buttons |
| `label` | Medium | 13 | Facts, legend, and bar values |
| `key` | Medium | 11 | Shortcut keys |

## Layout

- The margin is 28 points, and everything aligns to it on both sides.
- From top to bottom: algorithm buttons, name with facts and counters, current step with the legend, bars, playback controls, and list controls.
- Bars fill the width and scale between the list's minimum and maximum values. The shortest is 3 points tall. They show their values when each one has room. With narrower bars, only the highlighted ones do, when there is time to read them.
- A bracket under the bars spans the part of the list being worked on and names it.
- While comparing, two to seven charts share a grid. The line under each chart uses one scale for all of them, so its length is the sort's total work.

## Controls

- Every control is at least 44 points tall. Every button shows its shortcut key.
- The timeline's knob grows under the pointer and while it is dragged.
- Buttons have default, hover, selected, and disabled looks. Unavailable actions stay visible and disabled.
