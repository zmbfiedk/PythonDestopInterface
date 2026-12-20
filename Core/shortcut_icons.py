import tkinter as tk

from theme import COLORS


def draw_shortcut_icon(canvas: tk.Canvas, app_name: str, color: str) -> None:
    """Draw the shared line icon used by shortcuts and app headers."""
    ink = COLORS["ink"]

    if app_name == "Calculator":
        canvas.create_rectangle(10, 4, 43, 45, outline=ink, width=2)
        canvas.create_rectangle(15, 9, 38, 17, outline=color, width=2)
        for x in (18, 27, 36):
            for y in (24, 32, 40):
                canvas.create_oval(x - 1, y - 1, x + 1, y + 1, fill=ink, outline=ink)
    elif app_name == "Calendar":
        canvas.create_rectangle(7, 10, 46, 44, outline=ink, width=2)
        canvas.create_line(7, 20, 46, 20, fill=color, width=2)
        canvas.create_line(16, 6, 16, 14, fill=ink, width=2)
        canvas.create_line(37, 6, 37, 14, fill=ink, width=2)
        for x in (19, 28, 37):
            for y in (27, 35):
                canvas.create_oval(x - 1, y - 1, x + 1, y + 1, fill=ink, outline=ink)
    elif app_name == "Clock":
        canvas.create_oval(7, 5, 46, 44, outline=ink, width=2)
        canvas.create_line(27, 25, 27, 13, fill=color, width=2)
        canvas.create_line(27, 25, 37, 30, fill=ink, width=2)
        canvas.create_oval(25, 23, 29, 27, fill=ink, outline=ink)
    elif app_name == "Notes":
        canvas.create_polygon(
            11, 5, 34, 5, 43, 14, 43, 45, 11, 45,
            outline=ink,
            fill=COLORS["panel"],
            width=2,
        )
        canvas.create_line(34, 5, 34, 14, 43, 14, fill=color, width=2)
        for y in (23, 30, 37):
            canvas.create_line(17, y, 36, y, fill=ink, width=1)
    elif app_name == "Settings":
        for x1, y1, x2, y2 in (
            (27, 4, 27, 11),
            (27, 38, 27, 45),
            (6, 24, 13, 24),
            (41, 24, 48, 24),
            (12, 9, 17, 14),
            (37, 34, 42, 39),
            (12, 39, 17, 34),
            (37, 14, 42, 9),
        ):
            canvas.create_line(x1, y1, x2, y2, fill=ink, width=3)
        canvas.create_oval(14, 11, 40, 37, outline=ink, width=2)
        canvas.create_oval(22, 19, 32, 29, outline=color, width=2)
    elif app_name in ("Games", "Snake", "Pong", "Car Game"):
        canvas.create_oval(7, 12, 47, 39, outline=ink, width=2)
        canvas.create_line(16, 25, 25, 25, fill=color, width=3)
        canvas.create_line(20, 20, 20, 30, fill=color, width=3)
        canvas.create_oval(32, 20, 36, 24, fill=ink, outline=ink)
        canvas.create_oval(38, 27, 42, 31, fill=color, outline=color)
    else:
        canvas.create_polygon(
            6, 13, 21, 13, 25, 18, 48, 18, 48, 43, 6, 43,
            outline=ink,
            fill=COLORS["panel"],
            width=2,
        )
        canvas.create_line(8, 24, 46, 24, fill=color, width=2)
