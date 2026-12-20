import calendar as calendar_module
import datetime
import tkinter as tk
from tkinter import ttk

from Core.settings_store import SettingsStore
from Core.window_manager import create_application_window
from theme import COLORS, FONT_SIZES, SPACING, font_spec, load_font_families


class CalendarPanel:
    """Render a navigable, Monday-first calendar month."""

    def __init__(self, parent: ttk.Frame):
        self.today = datetime.date.today()
        self.year = self.today.year
        self.month = self.today.month
        settings = SettingsStore().load_settings()
        first_weekday = (
            calendar_module.SUNDAY
            if settings.first_day_of_week == "Sunday"
            else calendar_module.MONDAY
        )
        self.month_calendar = calendar_module.Calendar(
            firstweekday=first_weekday
        )

        self._configure_styles(parent)
        self._build(parent)
        self._render_month()

    @staticmethod
    def _configure_styles(parent: ttk.Frame) -> None:
        families = load_font_families(parent)
        style = ttk.Style(parent)
        style.configure(
            "CalendarMonth.TLabel",
            font=font_spec(
                families, "display", FONT_SIZES["calendar_month"], "bold"
            ),
        )
        style.configure(
            "CalendarWeekday.TLabel",
            font=font_spec(
                families, "text", FONT_SIZES["calendar_weekday"], "bold"
            ),
            anchor="center",
            padding=0,
        )
        style.configure(
            "CalendarDay.TLabel",
            font=font_spec(
                families, "text", FONT_SIZES["calendar_day"]
            ),
            anchor="center",
            padding=0,
        )
        style.configure(
            "CalendarToday.TLabel",
            font=font_spec(
                families, "text", FONT_SIZES["calendar_day"], "bold"
            ),
            foreground=COLORS["accent"],
            background=COLORS["panel"],
            anchor="center",
            padding=0,
        )

    def _build(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent)
        header.pack(fill="x")
        ttk.Button(
            header,
            text="Previous",
            style="CalendarNav.TButton",
            command=lambda: self._change_month(-1),
        ).pack(side="left")
        self.month_heading = ttk.Label(
            header,
            style="CalendarMonth.TLabel",
            anchor="center",
        )
        self.month_heading.pack(side="left", expand=True)
        ttk.Button(
            header,
            text="Next",
            style="CalendarNav.TButton",
            command=lambda: self._change_month(1),
        ).pack(side="right")

        self.days_grid = ttk.Frame(parent)
        self.days_grid.pack(fill="both", expand=True, pady=(SPACING["xs"], 0))
        weekdays = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
        if self.month_calendar.firstweekday == calendar_module.SUNDAY:
            weekdays = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")
        for column, weekday in enumerate(weekdays):
            self.days_grid.columnconfigure(column, weight=1, uniform="weekday")
            ttk.Label(
                self.days_grid,
                text=weekday,
                style="CalendarWeekday.TLabel",
            ).grid(row=0, column=column, sticky="nsew")
        for row in range(1, 7):
            self.days_grid.rowconfigure(row, weight=0)

    def _change_month(self, offset: int) -> None:
        month_index = self.year * 12 + self.month - 1 + offset
        year, month_index = divmod(month_index, 12)
        if not 1 <= year <= 9999:
            return
        self.year = year
        self.month = month_index + 1
        self._render_month()

    def _render_month(self) -> None:
        self.month_heading.configure(
            text=f"{calendar_module.month_name[self.month]} {self.year}"
        )
        for child in self.days_grid.grid_slaves():
            if int(child.grid_info()["row"]) > 0:
                child.destroy()

        weeks = self.month_calendar.monthdayscalendar(self.year, self.month)
        for row in range(1, 7):
            self.days_grid.rowconfigure(row, weight=0)
        for week_index, week in enumerate(weeks, start=1):
            self.days_grid.rowconfigure(week_index, weight=1)
            for weekday_index, day in enumerate(week):
                is_today = (
                    day != 0
                    and self.year == self.today.year
                    and self.month == self.today.month
                    and day == self.today.day
                )
                ttk.Label(
                    self.days_grid,
                    text=str(day) if day else "",
                    style="CalendarToday.TLabel" if is_today else "CalendarDay.TLabel",
                ).grid(
                    row=week_index,
                    column=weekday_index,
                    sticky="nsew",
                    padx=SPACING["xxs"],
                    pady=SPACING["xxs"],
                )


def build_calendar_panel(parent: ttk.Frame) -> None:
    CalendarPanel(parent)


def open_app(parent: tk.Misc) -> tk.Toplevel:
    return create_application_window(parent, "Calendar", build_calendar_panel)