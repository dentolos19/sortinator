# Design System

## Framework

- The interface is a single 800 × 600 pygame-ce window titled `Sortinator` with [`icon.ico`](icon.ico) as its icon.
- [`src/drawing.py`](src/drawing.py) draws everything with `pygame.draw.rect` and the default system font; there are no widgets or other UI libraries.

## Colors

Colors are RGB tuples in [`src/colors.py`](src/colors.py).

| Token | Value | Use |
| --- | --- | --- |
| `WHITE` | `(255, 255, 255)` | Window background |
| `BLACK` | `(0, 0, 0)` | Bars and text |
| `GREEN` | `(50, 255, 50)` | Bar placed by the current step |
| `RED` | `(255, 50, 50)` | Bar compared or moved by the current step |

## Layout

- The algorithm name is centered 20 pixels from the top with the default font at size 32.
- Bars fill the width with 50 pixels of padding on each side and at least 1 pixel each, and grow up from the bottom edge.
- Bar heights scale between the list's minimum and maximum values to fill the window below a 100-pixel top area.
