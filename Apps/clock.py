import datetime
import tkinter as tk
from tkinter import ttk

from Core.window_manager import create_application_window


class ClockPanel:
    """Display the local time and date, updating once per second."""

    def __init__(self, parent: ttk.Frame):
        self.parent = parent
        self.time_text = tk.StringVar(parent)
        self.date_text = tk.StringVar(parent)
        self._after_id = None

        style = ttk.Style(parent)
        style.configure(
            "ClockCaption.TLabel",
            font=("TkDefaultFont", 11, "bold"),
            foreground="#64748b",
            anchor="center",
        )
        style.configure(
            "ClockTime.TLabel",
            font=("TkDefaultFont", 48, "bold"),
            foreground="#0f172a",
            anchor="center",
        )
        style.configure(
            "ClockDate.TLabel",
            font=("TkDefaultFont", 16),
            foreground="#475569",
            anchor="center",
        )

        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        display = ttk.Frame(parent)
        display.grid(row=0, column=0, sticky="nsew")
        display.columnconfigure(0, weight=1)
        for row in range(3):
            display.rowconfigure(row, weight=1, uniform="clock")
        ttk.Label(
            display,
            text="LOCAL TIME",
            style="ClockCaption.TLabel",
        ).grid(row=0, column=0, sticky="s")
        ttk.Label(
            display,
            textvariable=self.time_text,
            style="ClockTime.TLabel",
        ).grid(row=1, column=0, pady=8)
        ttk.Label(
            display,
            textvariable=self.date_text,
            style="ClockDate.TLabel",
        ).grid(row=2, column=0, sticky="n")

        parent.bind("<Destroy>", self._on_destroy, add="+")
        self._update_time()

    def _update_time(self) -> None:
        self._after_id = None
        now = datetime.datetime.now().astimezone()
        self.time_text.set(now.strftime("%H:%M:%S"))
        self.date_text.set(now.strftime("%A, %B %d, %Y"))
        delay = max(1, 1000 - now.microsecond // 1000)
        self._after_id = self.parent.after(delay, self._update_time)

    def _on_destroy(self, event: tk.Event) -> None:
        if event.widget is self.parent and self._after_id is not None:
            self.parent.after_cancel(self._after_id)
            self._after_id = None


def build_clock_panel(parent: ttk.Frame) -> None:
    ClockPanel(parent)


def open_app(parent: tk.Misc) -> tk.Toplevel:
    return create_application_window(parent, "Clock", build_clock_panel)