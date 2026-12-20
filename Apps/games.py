import random
import tkinter as tk
from tkinter import ttk
from typing import Callable, Dict, Optional, Set

from Core.window_manager import create_application_window
from theme import COLORS, SPACING


GAMES = (
    ("Snake", "Grow your tail and avoid yourself.", "ARROW KEYS  /  MOVE"),
    ("Pong", "Keep the rally going; return the ball.", "W / S  /  MOVE PADDLE"),
    ("Car Game", "Steer around traffic and stay on the road.", "LEFT / RIGHT  /  STEER"),
)

CANVAS_WIDTH = 580
CANVAS_HEIGHT = 300


class GamePanel:
    """Own a game's input bindings and scheduled animation callback."""

    def __init__(self, parent: ttk.Frame) -> None:
        self.parent = parent
        self.canvas = tk.Canvas(
            parent,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            background=COLORS["paper"],
            highlightthickness=1,
            highlightbackground=COLORS["panel"],
            takefocus=True,
        )
        self.canvas.pack(fill="both", expand=True)
        self._after_id: Optional[str] = None
        self._bindings: Dict[str, str] = {}
        self.parent.bind("<Destroy>", self._on_destroy, add="+")

    def bind(self, sequence: str, callback: Callable[[tk.Event], object]) -> None:
        binding_id = self.canvas.bind(sequence, callback)
        if binding_id is not None:
            self._bindings[sequence] = binding_id

    def schedule(self, delay: int, callback: Callable[[], None]) -> None:
        self._after_id = self.parent.after(delay, callback)

    def focus(self) -> None:
        self.canvas.focus_set()

    def _on_destroy(self, event: tk.Event) -> None:
        if event.widget is not self.parent:
            return
        if self._after_id is not None:
            self.parent.after_cancel(self._after_id)
            self._after_id = None
        for sequence, binding_id in self._bindings.items():
            self.canvas.unbind(sequence, binding_id)
        self._bindings.clear()


class SnakeGame(GamePanel):
    CELL_SIZE = 20
    COLUMNS = CANVAS_WIDTH // CELL_SIZE
    ROWS = CANVAS_HEIGHT // CELL_SIZE

    def __init__(self, parent: ttk.Frame) -> None:
        super().__init__(parent)
        self.bind("<KeyPress>", self._on_key)
        self._restart()
        self.canvas.after_idle(self.focus)

    def _restart(self) -> None:
        if self._after_id is not None:
            self.parent.after_cancel(self._after_id)
            self._after_id = None
        self.snake = [(self.COLUMNS // 2, self.ROWS // 2)]
        self.direction = (1, 0)
        self.next_direction = self.direction
        self.score = 0
        self.game_over = False
        self._place_food()
        self._draw()
        self.schedule(140, self._tick)

    def _place_food(self) -> None:
        empty = [
            (x, y)
            for x in range(self.COLUMNS)
            for y in range(self.ROWS)
            if (x, y) not in self.snake
        ]
        self.food = random.choice(empty) if empty else None

    def _on_key(self, event: tk.Event) -> str:
        if event.keysym.lower() == "r" and self.game_over:
            self._restart()
            return "break"
        directions = {
            "Up": (0, -1),
            "Down": (0, 1),
            "Left": (-1, 0),
            "Right": (1, 0),
        }
        direction = directions.get(event.keysym)
        if direction and direction != (-self.direction[0], -self.direction[1]):
            self.next_direction = direction
        return "break"

    def _tick(self) -> None:
        self._after_id = None
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        next_head = (head_x + self.direction[0], head_y + self.direction[1])
        growing = next_head == self.food
        body = self.snake if growing else self.snake[:-1]
        if (
            next_head[0] < 0
            or next_head[0] >= self.COLUMNS
            or next_head[1] < 0
            or next_head[1] >= self.ROWS
            or next_head in body
        ):
            self.game_over = True
            self._draw()
            return

        self.snake.insert(0, next_head)
        if growing:
            self.score += 1
            self._place_food()
            if self.food is None:
                self.game_over = True
                self._draw()
                return
        else:
            self.snake.pop()
        self._draw()
        self.schedule(140, self._tick)

    def _draw(self) -> None:
        self.canvas.delete("all")
        for x, y in self.snake:
            self.canvas.create_rectangle(
                x * self.CELL_SIZE + 1,
                y * self.CELL_SIZE + 1,
                (x + 1) * self.CELL_SIZE - 1,
                (y + 1) * self.CELL_SIZE - 1,
                fill=COLORS["forest"],
                outline="",
            )
        if self.food is not None:
            food_x, food_y = self.food
            self.canvas.create_oval(
                food_x * self.CELL_SIZE + 4,
                food_y * self.CELL_SIZE + 4,
                (food_x + 1) * self.CELL_SIZE - 4,
                (food_y + 1) * self.CELL_SIZE - 4,
                fill=COLORS["accent"],
                outline="",
            )
        self.canvas.create_text(
            10,
            10,
            anchor="nw",
            text=f"SCORE  {self.score}",
            fill=COLORS["ink"],
            font=("Consolas", 10, "bold"),
        )
        if self.game_over:
            self.canvas.create_text(
                CANVAS_WIDTH // 2,
                CANVAS_HEIGHT // 2,
                text="GAME OVER  /  PRESS R TO RESTART",
                fill=COLORS["accent"],
                font=("Consolas", 13, "bold"),
            )


class PongGame(GamePanel):
    PADDLE_HEIGHT = 64

    def __init__(self, parent: ttk.Frame) -> None:
        super().__init__(parent)
        self.bind("<KeyPress>", self._on_key_press)
        self.bind("<KeyRelease>", self._on_key_release)
        self.bind("<FocusOut>", self._on_focus_out)
        self.keys: Set[str] = set()
        self.player_y = CANVAS_HEIGHT / 2
        self.cpu_y = CANVAS_HEIGHT / 2
        self.player_score = 0
        self.cpu_score = 0
        self._reset_ball(random.choice((-1, 1)))
        self._draw()
        self.canvas.after_idle(self.focus)
        self.schedule(16, self._tick)

    def _reset_ball(self, horizontal_direction: int) -> None:
        self.ball_x = CANVAS_WIDTH / 2
        self.ball_y = CANVAS_HEIGHT / 2
        self.ball_dx = 4 * horizontal_direction
        self.ball_dy = random.choice((-3, -2, 2, 3))

    def _on_key_press(self, event: tk.Event) -> str:
        self.keys.add(event.keysym.lower())
        return "break"

    def _on_key_release(self, event: tk.Event) -> str:
        self.keys.discard(event.keysym.lower())
        return "break"

    def _on_focus_out(self, event: tk.Event) -> None:
        if event.widget is self.canvas:
            self.keys.clear()

    def _tick(self) -> None:
        self._after_id = None
        if "w" in self.keys:
            self.player_y = max(self.PADDLE_HEIGHT / 2, self.player_y - 6)
        if "s" in self.keys:
            self.player_y = min(
                CANVAS_HEIGHT - self.PADDLE_HEIGHT / 2,
                self.player_y + 6,
            )

        self.ball_x += self.ball_dx
        self.ball_y += self.ball_dy
        if self.ball_y <= 8 or self.ball_y >= CANVAS_HEIGHT - 8:
            self.ball_dy = -self.ball_dy

        if (
            self.ball_dx < 0
            and 24 <= self.ball_x <= 40
            and abs(self.ball_y - self.player_y) <= self.PADDLE_HEIGHT / 2 + 8
        ):
            self.ball_dx = abs(self.ball_dx)
        elif (
            self.ball_dx > 0
            and CANVAS_WIDTH - 40 <= self.ball_x <= CANVAS_WIDTH - 24
            and abs(self.ball_y - self.cpu_y) <= self.PADDLE_HEIGHT / 2 + 8
        ):
            self.ball_dx = -abs(self.ball_dx)

        self.cpu_y += max(-2.5, min(2.5, self.ball_y - self.cpu_y))
        if self.ball_x < 0:
            self.cpu_score += 1
            self._reset_ball(1)
        elif self.ball_x > CANVAS_WIDTH:
            self.player_score += 1
            self._reset_ball(-1)
        self._draw()
        self.schedule(16, self._tick)

    def _draw(self) -> None:
        self.canvas.delete("all")
        self.canvas.create_line(
            CANVAS_WIDTH / 2,
            0,
            CANVAS_WIDTH / 2,
            CANVAS_HEIGHT,
            fill=COLORS["panel"],
            dash=(5, 6),
        )
        self.canvas.create_text(
            CANVAS_WIDTH / 2,
            20,
            text=f"{self.player_score}  —  {self.cpu_score}",
            fill=COLORS["ink"],
            font=("Consolas", 16, "bold"),
        )
        for x, y in ((32, self.player_y), (CANVAS_WIDTH - 32, self.cpu_y)):
            self.canvas.create_rectangle(
                x - 5,
                y - self.PADDLE_HEIGHT / 2,
                x + 5,
                y + self.PADDLE_HEIGHT / 2,
                fill=COLORS["forest"],
                outline="",
            )
        self.canvas.create_oval(
            self.ball_x - 8,
            self.ball_y - 8,
            self.ball_x + 8,
            self.ball_y + 8,
            fill=COLORS["accent"],
            outline="",
        )


class CarGame(GamePanel):
    LANES = (CANVAS_WIDTH // 2 - 90, CANVAS_WIDTH // 2, CANVAS_WIDTH // 2 + 90)
    CAR_Y = CANVAS_HEIGHT - 45

    def __init__(self, parent: ttk.Frame) -> None:
        super().__init__(parent)
        self.bind("<KeyPress>", self._on_key)
        self._restart()
        self.canvas.after_idle(self.focus)

    def _restart(self) -> None:
        if self._after_id is not None:
            self.parent.after_cancel(self._after_id)
            self._after_id = None
        self.lane = 1
        self.obstacles = []
        self.ticks = 0
        self.score = 0
        self.game_over = False
        self._draw()
        self.schedule(50, self._tick)

    def _on_key(self, event: tk.Event) -> str:
        if event.keysym.lower() == "r" and self.game_over:
            self._restart()
        elif not self.game_over and event.keysym in ("Left", "Right"):
            self.lane = max(0, min(2, self.lane + (1 if event.keysym == "Right" else -1)))
            self._draw()
        return "break"

    def _tick(self) -> None:
        self._after_id = None
        if self.game_over:
            return
        self.ticks += 1
        if self.ticks % 24 == 0:
            self.obstacles.append(
                [random.randrange(3), -30]
            )
        for obstacle in self.obstacles:
            obstacle[1] += 5
        self.obstacles = [
            obstacle for obstacle in self.obstacles if obstacle[1] < CANVAS_HEIGHT + 25
        ]
        self.score += 1
        if any(
            lane == self.lane and abs(y - self.CAR_Y) < 34
            for lane, y in self.obstacles
        ):
            self.game_over = True
            self._draw()
            return
        self._draw()
        self.schedule(50, self._tick)

    def _draw(self) -> None:
        self.canvas.delete("all")
        road_left = self.LANES[0] - 42
        road_right = self.LANES[2] + 42
        self.canvas.create_rectangle(
            road_left,
            0,
            road_right,
            CANVAS_HEIGHT,
            fill=COLORS["panel"],
            outline="",
        )
        for x in (self.LANES[0] + 45, self.LANES[1] + 45):
            for y in range(-20, CANVAS_HEIGHT, 50):
                offset = (self.ticks * 5) % 50
                self.canvas.create_line(
                    x,
                    y + offset,
                    x,
                    y + offset + 24,
                    fill=COLORS["paper"],
                    width=3,
                )
        for lane, y in self.obstacles:
            self._draw_car(self.LANES[lane], y, COLORS["accent"])
        self._draw_car(self.LANES[self.lane], self.CAR_Y, COLORS["forest"])
        self.canvas.create_text(
            10,
            10,
            anchor="nw",
            text=f"DISTANCE  {self.score}",
            fill=COLORS["ink"],
            font=("Consolas", 10, "bold"),
        )
        if self.game_over:
            self.canvas.create_text(
                CANVAS_WIDTH // 2,
                CANVAS_HEIGHT // 2,
                text="CRASH  /  PRESS R TO RESTART",
                fill=COLORS["accent"],
                font=("Consolas", 13, "bold"),
            )

    def _draw_car(self, x: int, y: int, color: str) -> None:
        self.canvas.create_rectangle(
            x - 18,
            y - 25,
            x + 18,
            y + 25,
            fill=color,
            outline=COLORS["ink"],
        )


def build_games_hub(parent: ttk.Frame) -> None:
    ttk.Label(
        parent,
        text="A little play between tasks.",
        style="AppBody.TLabel",
    ).pack(anchor="w", pady=(0, SPACING["md"]))

    for game_name, description, controls in GAMES:
        card = ttk.Frame(parent, padding=SPACING["sm"])
        card.pack(fill="x", pady=(0, SPACING["sm"]))
        card.columnconfigure(0, weight=1)

        ttk.Label(card, text=game_name, style="AppTitle.TLabel").grid(
            row=0,
            column=0,
            sticky="w",
        )
        ttk.Label(card, text=description, style="AppBody.TLabel").grid(
            row=1,
            column=0,
            sticky="w",
            pady=(SPACING["xxs"], 0),
        )
        ttk.Label(card, text=controls, style="AppEyebrow.TLabel").grid(
            row=2,
            column=0,
            sticky="w",
            pady=(SPACING["xs"], 0),
        )
        ttk.Button(
            card,
            text="PLAY",
            style="LauncherAction.TButton",
            command=lambda name=game_name: _launch_game(name, parent),
        ).grid(row=0, column=1, rowspan=3, padx=(SPACING["md"], 0))


def _build_game(
    parent: ttk.Frame,
    game_type: type[GamePanel],
) -> None:
    ttk.Label(
        parent,
        text="Use the keys shown in the Games hub. Press R to restart after a crash.",
        style="AppBody.TLabel",
    ).pack(anchor="w", pady=(0, SPACING["sm"]))
    game_type(parent)


def _launch_game(game_name: str, parent: ttk.Frame) -> None:
    from Core.app_manager import launch_app

    launch_app(game_name, parent.winfo_toplevel())


def _open_game(parent: tk.Misc, name: str, game_type: type[GamePanel]) -> tk.Toplevel:
    window = create_application_window(
        parent,
        name,
        lambda body: _build_game(body, game_type),
    )
    window.geometry("720x500")
    return window


def open_snake(parent: tk.Misc) -> tk.Toplevel:
    return _open_game(parent, "Snake", SnakeGame)


def open_pong(parent: tk.Misc) -> tk.Toplevel:
    return _open_game(parent, "Pong", PongGame)


def open_car_game(parent: tk.Misc) -> tk.Toplevel:
    return _open_game(parent, "Car Game", CarGame)


def open_app(parent: tk.Misc) -> tk.Toplevel:
    return create_application_window(parent, "Games", build_games_hub)
