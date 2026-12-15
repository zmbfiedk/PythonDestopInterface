import tkinter as tk
from tkinter import ttk

from Core.navigation import add_home_navigation


def create_application_window(parent: tk.Misc, app_name: str) -> tk.Toplevel:
    """Create the shared top-level window shell for an application."""
    window = tk.Toplevel(parent)
    window.title(app_name)
    window.geometry("720x480")
    window.minsize(480, 320)

    content = ttk.Frame(window, padding=32)
    content.pack(fill="both", expand=True)
    add_home_navigation(parent, window, content)
    ttk.Label(
        content,
        text=app_name,
        font=("TkDefaultFont", 20, "bold"),
    ).pack(anchor="w")
    ttk.Label(
        content,
        text="This application is not implemented yet.",
    ).pack(anchor="w", pady=(12, 0))
    return window