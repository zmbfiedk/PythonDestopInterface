import datetime
import tkinter as tk
from tkinter import ttk

from Core.settings_store import SettingsStore
from Core.window_manager import create_application_window
from theme import COLORS, FONT_SIZES, SPACING, font_spec, load_font_families


class ClockPanel:
    """Display the local time and date, updating once per second."""

    def __init__(self, parent: ttk.Frame):
        self.parent = parent
        self.time_text = tk.StringVar(parent)
        self.date_text = tk.StringVar(parent)
        self._after_id = None
        self.settings = SettingsStore().load_settings()
        families = load_font_families(parent)

        style = ttk.Style(parent)
        style.configure(
            "ClockCaption.TLabel",
            font=font_spec(
                families, "mono", FONT_SIZES["clock_caption"], "bold"
            ),
            foreground=COLORS["forest"],
            anchor="center",
        )
        style.configure(
            "ClockTime.TLabel",
            font=font_spec(
                families, "text", FONT_SIZES["clock_display"], "bold"
            ),
            foreground=COLORS["ink"],
            anchor="center",
        )
        style.configure(
            "ClockDate.TLabel",
            font=font_spec(
                families, "text", FONT_SIZES["clock_date"]
            ),
            foreground=COLORS["forest"],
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
        ).grid(row=1, column=0, pady=SPACING["sm"])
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
        twelve_hour = self.settings.time_format == "12-hour"
        time_format = "%I:%M:%S %p" if twelve_hour else "%H:%M:%S"
        if not self.settings.show_seconds:
            time_format = time_format.replace(":%S", "")
        formatted_time = now.strftime(time_format)
        self.time_text.set(
            formatted_time.lstrip("0") if twelve_hour else formatted_time
        )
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