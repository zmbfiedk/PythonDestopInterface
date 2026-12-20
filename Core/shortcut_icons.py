import tkinter as tk

from theme import COLORS


def draw_shortcut_icon(canvas: tk.Canvas, app_name: str, color: str) -> None:
    """Draw a small, dependency-free icon for a desktop shortcut."""
    background = COLORS["panel"]
    if app_name == "Calculator":
        canvas.create_rectangle(13, 5, 43, 51, outline=color, width=2)
        canvas.create_rectangle(18, 10, 38, 19, outline=color, width=2)
        for x in (20, 28, 36):
            for y in (27, 35, 43):
                canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill=color, outline=color)
    elif app_name == "Calendar":
        canvas.create_rectangle(9, 11, 47, 46, outline=color, width=2)
        canvas.create_line(9, 21, 47, 21, fill=color, width=2)
        canvas.create_line(18, 7, 18, 15, fill=color, width=3)
        canvas.create_line(38, 7, 38, 15, fill=color, width=3)
        for x in (22, 32):
            canvas.create_line(x, 25, x, 42, fill=color)
        for y in (31, 37):
            canvas.create_line(13, y, 43, y, fill=color)
    elif app_name == "Clock":
        canvas.create_oval(9, 7, 47, 45, outline=color, width=2)
        canvas.create_line(28, 26, 28, 15, fill=color, width=3)
        canvas.create_line(28, 26, 37, 31, fill=color, width=3)
        canvas.create_oval(25, 23, 31, 29, fill=color, outline=color)
    elif app_name == "Notes":
        canvas.create_polygon(
            13, 6, 36, 6, 43, 13, 43, 50, 13, 50,
            fill=background, outline=color, width=2,
        )
        canvas.create_line(36, 7, 36, 14, 43, 14, fill=color, width=2)
        for y in (24, 31, 38):
            canvas.create_line(19, y, 36, y, fill=color, width=2)
        canvas.create_line(32, 45, 45, 32, fill=color, width=3)
    elif app_name == "Settings":
        for x1, y1, x2, y2 in (
            (28, 4, 28, 11), (28, 41, 28, 48),
            (6, 26, 13, 26), (43, 26, 50, 26),
            (12, 10, 17, 15), (39, 37, 44, 42),
            (12, 42, 17, 37), (39, 15, 44, 10),
        ):
            canvas.create_line(x1, y1, x2, y2, fill=color, width=4)
        canvas.create_oval(14, 12, 42, 40, outline=color, width=4)
        canvas.create_oval(23, 21, 33, 31, fill=background, outline=color, width=2)
    else:
        canvas.create_polygon(
            7, 14, 21, 14, 25, 19, 49, 19, 49, 44, 7, 44,
            fill=color, outline=color, width=2,
        )
        canvas.create_line(9, 24, 47, 24, fill=COLORS["paper"], width=2)
