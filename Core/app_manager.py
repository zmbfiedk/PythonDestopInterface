import tkinter as tk

from Apps import calculator, calendar, clock, file_manager, notes, settings


APP_LAUNCHERS = {
    "Calculator": calculator.open_app,
    "Calendar": calendar.open_app,
    "Clock": clock.open_app,
    "Notes": notes.open_app,
    "Settings": settings.open_app,
    "File Manager": file_manager.open_app,
}


def launch_app(app_name: str, parent: tk.Misc) -> tk.Toplevel:
    """Open the selected app, or raise an error for an unknown shortcut."""
    if app_name not in APP_LAUNCHERS:
        raise ValueError(f"Unknown application: {app_name}")
    return APP_LAUNCHERS[app_name](parent)