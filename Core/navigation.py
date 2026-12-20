import tkinter as tk
from tkinter import ttk

from theme import SPACING


def return_to_home(home_window: tk.Misc, application_window: tk.Toplevel) -> None:
    """Close the current app window and bring the desktop home screen forward."""
    application_window.destroy()
    home_window.deiconify()
    home_window.lift()
    home_window.focus_set()


def add_home_navigation(
    home_window: tk.Misc,
    application_window: tk.Toplevel,
    container: ttk.Frame,
) -> None:
    """Add the shared Home action and window-close navigation behavior."""
    ttk.Button(
        container,
        text="Home",
        style="AppNavigation.TButton",
        command=lambda: return_to_home(home_window, application_window),
    ).pack(anchor="w", pady=(0, SPACING["app_nav"]))
    application_window.protocol(
        "WM_DELETE_WINDOW",
        lambda: return_to_home(home_window, application_window),
    )