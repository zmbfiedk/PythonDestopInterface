import tkinter as tk

from Apps import calculator, calendar, clock, file_manager, games, notes, settings


APP_LAUNCHERS = {
    "Calculator": calculator.open_app,
    "Calendar": calendar.open_app,
    "Clock": clock.open_app,
    "Notes": notes.open_app,
    "Settings": settings.open_app,
    "File Manager": file_manager.open_app,
    "Games": games.open_app,
    "Snake": games.open_snake,
    "Pong": games.open_pong,
    "Car Game": games.open_car_game,
}


def launch_app(app_name: str, parent: tk.Misc) -> tk.Toplevel:
    """Open the selected app, or raise an error for an unknown shortcut."""
    if app_name not in APP_LAUNCHERS:
        raise ValueError(f"Unknown application: {app_name}")
    return APP_LAUNCHERS[app_name](parent)