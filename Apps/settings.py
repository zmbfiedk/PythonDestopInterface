import tkinter as tk
from tkinter import messagebox, ttk

from Core.settings_store import AppSettings, SettingsStore
from Core.window_manager import create_application_window
from theme import SPACING


class SettingsPanel:
    """Display and save grouped application preferences."""

    def __init__(self, parent: ttk.Frame):
        self.parent = parent
        self.store = SettingsStore()
        self.status = tk.StringVar(parent, value="")

        try:
            settings = self.store.load_settings()
        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Settings error",
                f"Could not load settings:\n{error}",
                parent=parent.winfo_toplevel(),
            )
            settings = AppSettings()
            self.status.set(
                "Defaults are shown. Saving will replace the invalid file."
            )

        self.time_format = tk.StringVar(parent, value=settings.time_format)
        self.show_seconds = tk.BooleanVar(parent, value=settings.show_seconds)
        self.first_day_of_week = tk.StringVar(
            parent,
            value=settings.first_day_of_week,
        )
        self._build(parent)

    def _build(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(2, weight=1)
        ttk.Label(
            parent,
            text="Choose how your desktop apps behave.",
            style="AppBody.TLabel",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, SPACING["md"]),
        )

        clock_group = ttk.LabelFrame(
            parent,
            text="Clock",
            padding=SPACING["md"],
        )
        clock_group.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, SPACING["sm"]),
        )
        clock_group.columnconfigure(1, weight=1)
        ttk.Label(clock_group, text="Time format").grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, SPACING["md"]),
        )
        ttk.Combobox(
            clock_group,
            textvariable=self.time_format,
            values=("12-hour", "24-hour"),
            state="readonly",
            width=14,
        ).grid(row=0, column=1, sticky="w")
        ttk.Checkbutton(
            clock_group,
            text="Show seconds",
            variable=self.show_seconds,
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(SPACING["sm"], 0),
        )

        calendar_group = ttk.LabelFrame(
            parent,
            text="Calendar",
            padding=SPACING["md"],
        )
        calendar_group.grid(row=2, column=0, sticky="new")
        ttk.Label(calendar_group, text="First day of the week").pack(anchor="w")
        choices = ttk.Frame(calendar_group)
        choices.pack(anchor="w", pady=(SPACING["xs"], 0))
        for day in ("Monday", "Sunday"):
            ttk.Radiobutton(
                choices,
                text=day,
                value=day,
                variable=self.first_day_of_week,
            ).pack(side="left", padx=(0, SPACING["md"]))

        footer = ttk.Frame(parent)
        footer.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(SPACING["md"], 0),
        )
        footer.columnconfigure(0, weight=1)
        ttk.Label(
            footer,
            textvariable=self.status,
            style="AppBody.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Button(
            footer,
            text="Save changes",
            command=self._save,
        ).grid(row=0, column=1, sticky="e")

    def _save(self) -> None:
        settings = AppSettings(
            time_format=self.time_format.get(),
            show_seconds=self.show_seconds.get(),
            first_day_of_week=self.first_day_of_week.get(),
        )
        try:
            self.store.save_settings(settings)
        except (OSError, ValueError) as error:
            self.status.set("Settings could not be saved.")
            messagebox.showerror(
                "Settings error",
                f"Could not save settings:\n{error}",
                parent=self.parent.winfo_toplevel(),
            )
            return

        self.status.set("Changes saved. Reopen Clock or Calendar to apply them.")


def build_settings_panel(parent: ttk.Frame) -> None:
    SettingsPanel(parent)


def open_app(parent: tk.Misc) -> tk.Toplevel:
    return create_application_window(parent, "Settings", build_settings_panel)
