import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from Core.navigation import add_home_navigation
from Core.shortcut_icons import draw_shortcut_icon
from theme import COLORS, SPACING, configure_theme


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
    heading = ttk.Frame(content)
    heading.pack(fill="x", pady=(0, SPACING["app_gap"]))
    identity = ttk.Frame(heading)
    identity.pack(side="left")
    icon = tk.Canvas(
        identity,
        width=52,
        height=50,
        background=COLORS["paper"],
        highlightthickness=0,
    )
    icon.pack(side="left", padx=(0, SPACING["sm"]))
    draw_shortcut_icon(icon, app_name, COLORS["accent"])

    title_stack = ttk.Frame(identity)
    title_stack.pack(side="left", pady=(SPACING["xs"], 0))
    ttk.Label(
        title_stack,
        text="DESKTOP UTILITY",
        style="AppEyebrow.TLabel",
    ).pack(anchor="w")
    ttk.Label(
        title_stack,
        text=app_name,
        style="AppTitle.TLabel",
    ).pack(anchor="w")
    add_home_navigation(parent, window, heading)

    ttk.Frame(
        content,
        height=1,
        style="AppDivider.TFrame",
    ).pack(fill="x", pady=(0, SPACING["app_gap"]))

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