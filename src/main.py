import pygame

from algorithms import ALGORITHMS
from canvas import ROOT
from drawing import MINIMUM_SIZE, SIZE, Drawing, View
from lists import ORDERS, SIZES, generate_list
from playback import Playback, change_speed

KEYS = {
    pygame.K_SPACE: "toggle",
    pygame.K_LEFT: "back",
    pygame.K_RIGHT: "forward",
    pygame.K_b: "restart",
    pygame.K_c: "compare",
    pygame.K_l: "order",
    pygame.K_r: "shuffle",
    pygame.K_LEFTBRACKET: "size down",
    pygame.K_RIGHTBRACKET: "size up",
    pygame.K_DOWN: "speed down",
    pygame.K_UP: "speed up",
} | {pygame.K_1 + index: f"algorithm {index}" for index in range(len(ALGORITHMS))}
REPEATING = ("back", "forward")
MODIFIERS = pygame.KMOD_ALT | pygame.KMOD_CTRL | pygame.KMOD_META


class App:
    def __init__(self):
        self.algorithm = ALGORITHMS[0]
        self.chosen = {0, 1, 4, 5}
        self.comparing = False
        self.dragging = False
        self.held = set()
        self.order = ORDERS[0]
        self.running = True
        self.size = 50
        self.speed = 60
        self.shuffle()

    @property
    def view(self):
        pointer = pygame.mouse.get_pos() if pygame.mouse.get_focused() else None
        return View(
            self.playback,
            self.algorithm,
            tuple(ALGORITHMS[index] for index in sorted(self.chosen)),
            self.comparing,
            self.speed,
            self.size,
            self.order,
            pointer,
            self.dragging,
        )

    def shuffle(self):
        self.values = generate_list(self.size, order=self.order)
        self.reset()

    def reset(self):
        """Go back to the start of the same list with the current algorithms."""
        if self.comparing:
            algorithms = [ALGORITHMS[index] for index in sorted(self.chosen)]
        else:
            algorithms = [self.algorithm]
        self.playback = Playback(algorithms, self.values)

    def run(self, command, slides=True):
        name, _, argument = command.partition(" ")
        direction = 1 if argument == "up" else -1

        match name:
            case "algorithm":
                self.pick(int(argument))
            case "back":
                self.playback.step_back(slides)
            case "compare":
                self.comparing = not self.comparing
                self.reset()
            case "forward":
                self.playback.step_forward(slides)
            case "order":
                index = (ORDERS.index(self.order) + 1) % len(ORDERS)
                self.order = ORDERS[index]
                self.shuffle()
            case "restart":
                self.playback.seek(0)
            case "shuffle":
                self.shuffle()
            case "size":
                index = SIZES.index(self.size) + direction
                if 0 <= index < len(SIZES):
                    self.size = SIZES[index]
                    self.shuffle()
            case "speed":
                self.speed = change_speed(self.speed, direction)
            case "toggle":
                self.playback.toggle()

    def pick(self, index):
        if self.comparing:
            self.chosen ^= {index}
        else:
            self.algorithm = ALGORITHMS[index]
        self.reset()

    def handle(self, event, drawing):
        """Respond to an event and report if the window has to be redrawn."""
        match event.type:
            case pygame.QUIT:
                self.running = False
            case pygame.KEYDOWN:
                command = KEYS.get(event.key)
                if command is None or getattr(event, "mod", 0) & MODIFIERS:
                    return False
                is_repeat = event.key in self.held
                if is_repeat and command not in REPEATING:
                    return False
                self.held.add(event.key)
                # Repeats come faster than bars can slide.
                self.run(command, slides=not is_repeat)
            case pygame.KEYUP:
                self.held.discard(event.key)
                return False
            case pygame.WINDOWFOCUSLOST:
                self.held.clear()
                self.dragging = False
            case pygame.MOUSEBUTTONDOWN if event.button == 1:
                if drawing.timeline_area.collidepoint(event.pos):
                    self.dragging = True
                    self.scrub(event.pos[0], drawing.timeline)
                for control in drawing.controls:
                    if control.rect.collidepoint(event.pos):
                        self.run(control.command)
                        break
            case pygame.MOUSEBUTTONUP if event.button == 1:
                self.dragging = False
            case pygame.MOUSEMOTION if self.dragging:
                self.scrub(event.pos[0], drawing.timeline)
        return True

    def scrub(self, x, timeline):
        share = (x - timeline.x) / timeline.width
        self.playback.seek(round(share * self.playback.total))


def get_target(window):
    """The window's surface and its pixels per point, which can change between displays."""
    surface = window.get_surface()
    return surface, surface.width / window.size[0]


def main():
    pygame.init()
    pygame.key.set_repeat(350, 40)

    window = pygame.Window("Sortinator", SIZE, allow_high_dpi=True, resizable=True)
    window.minimum_size = MINIMUM_SIZE
    window.set_icon(pygame.image.load(ROOT / "icon.ico"))

    app = App()
    drawing = Drawing(*get_target(window))
    clock = pygame.Clock()
    changed = True

    while app.running:
        if changed:
            drawing.canvas.use(*get_target(window))
            drawing.draw(app.view)
            window.flip()

        seconds = min(clock.tick(60) / 1000, 0.1)
        changed = app.playback.update(seconds, app.speed)
        for event in pygame.event.get():
            changed = app.handle(event, drawing) or changed

    pygame.quit()


if __name__ == "__main__":
    main()
