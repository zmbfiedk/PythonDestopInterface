import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from Core.navigation import add_home_navigation


def create_application_window(
    parent: tk.Misc,
    app_name: str,
    content_builder: Optional[Callable[[ttk.Frame], None]] = None,
) -> tk.Toplevel:
    """Create the shared top-level window shell for an application."""
    window = tk.Toplevel(parent)
    window.title(app_name)
    window.geometry("720x480")
    window.minsize(480, 320)

    style = ttk.Style(window)
    style.configure(
        "AppNavigation.TButton",
        font=("TkDefaultFont", 12, "bold"),
    )
    style.configure(
        "AppTitle.TLabel",
        font=("TkDefaultFont", 24, "bold"),
    )
    style.configure(
        "AppBody.TLabel",
        font=("TkDefaultFont", 14),
    )

    content = ttk.Frame(window, padding=32)
    content.pack(fill="both", expand=True)
    add_home_navigation(parent, window, content)
    ttk.Label(
        content,
        text=app_name,
        style="AppTitle.TLabel",
    ).pack(anchor="w")

    body = ttk.Frame(content)
    body.pack(fill="both", expand=True, pady=(16, 0))
    if content_builder is None:
        ttk.Label(
            body,
            text="This application is not implemented yet.",
            style="AppBody.TLabel",
        ).pack(anchor="w")
    else:
        content_builder(body)
    return window