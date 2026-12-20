import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from Core.navigation import add_home_navigation
from theme import SPACING, configure_theme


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

    configure_theme(window)

    content = ttk.Frame(window, padding=SPACING["app_page"])
    content.pack(fill="both", expand=True)
    add_home_navigation(parent, window, content)
    ttk.Label(
        content,
        text=app_name,
        style="AppTitle.TLabel",
    ).pack(anchor="w")

    body = ttk.Frame(content)
    body.pack(fill="both", expand=True, pady=(SPACING["app_gap"], 0))
    if content_builder is None:
        ttk.Label(
            body,
            text="This application is not implemented yet.",
            style="AppBody.TLabel",
        ).pack(anchor="w")
    else:
        content_builder(body)
    return window