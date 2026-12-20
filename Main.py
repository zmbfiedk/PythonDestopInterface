import datetime
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Dict, Optional, Tuple

from Core.app_manager import launch_app
from Core.settings_store import AppSettings, SettingsStore
from theme import (
    COLORS,
    FONT_SIZES,
    SPACING,
    configure_theme,
    font_spec,
    set_active_theme,
)


APPS = (
    ("Calculator", "Quick sums, clear answers."),
    ("Calendar", "Dates at a glance."),
    ("Clock", "Keep an eye on time."),
    ("Notes", "Thoughts worth keeping."),
    ("File Manager", "Find what is on disk."),
    ("Settings", "Set your defaults."),
)


def _draw_icon(canvas: tk.Canvas, app_name: str) -> None:
    ink = COLORS["ink"]
    accent = COLORS["accent"]

    if app_name == "Calculator":
        canvas.create_rectangle(10, 4, 43, 45, outline=ink, width=2)
        canvas.create_rectangle(15, 9, 38, 17, outline=accent, width=2)
        for x in (18, 27, 36):
            for y in (24, 32, 40):
                canvas.create_oval(x - 1, y - 1, x + 1, y + 1, fill=ink, outline=ink)
    elif app_name == "Calendar":
        canvas.create_rectangle(7, 10, 46, 44, outline=ink, width=2)
        canvas.create_line(7, 20, 46, 20, fill=accent, width=2)
        canvas.create_line(16, 6, 16, 14, fill=ink, width=2)
        canvas.create_line(37, 6, 37, 14, fill=ink, width=2)
        for x in (19, 28, 37):
            for y in (27, 35):
                canvas.create_oval(x - 1, y - 1, x + 1, y + 1, fill=ink, outline=ink)
    elif app_name == "Clock":
        canvas.create_oval(7, 5, 46, 44, outline=ink, width=2)
        canvas.create_line(27, 25, 27, 13, fill=accent, width=2)
        canvas.create_line(27, 25, 37, 30, fill=ink, width=2)
        canvas.create_oval(25, 23, 29, 27, fill=ink, outline=ink)
    elif app_name == "Notes":
        canvas.create_polygon(
            11, 5, 34, 5, 43, 14, 43, 45, 11, 45,
            outline=ink,
            fill=COLORS["panel"],
            width=2,
        )
        canvas.create_line(34, 5, 34, 14, 43, 14, fill=accent, width=2)
        for y in (23, 30, 37):
            canvas.create_line(17, y, 36, y, fill=ink, width=1)
    elif app_name == "Settings":
        for x1, y1, x2, y2 in (
            (27, 4, 27, 11),
            (27, 38, 27, 45),
            (6, 24, 13, 24),
            (41, 24, 48, 24),
            (12, 9, 17, 14),
            (37, 34, 42, 39),
            (12, 39, 17, 34),
            (37, 14, 42, 9),
        ):
            canvas.create_line(x1, y1, x2, y2, fill=ink, width=3)
        canvas.create_oval(14, 11, 40, 37, outline=ink, width=2)
        canvas.create_oval(22, 19, 32, 29, outline=accent, width=2)
    else:
        canvas.create_polygon(
            6, 13, 21, 13, 25, 18, 48, 18, 48, 43, 6, 43,
            outline=ink,
            fill=COLORS["panel"],
            width=2,
        )
        canvas.create_line(8, 24, 46, 24, fill=accent, width=2)


def _bind_clickable_card(
    root: tk.Tk,
    card: tk.Frame,
    widgets: Tuple[tk.Widget, ...],
    command: Callable[[], object],
) -> None:
    state = {"hovered": False, "focused": False}

    def refresh() -> None:
        active = state["hovered"] or state["focused"]
        background = COLORS["paper"] if state["hovered"] else COLORS["panel"]
        card.configure(
            background=background,
            highlightbackground=COLORS["accent"] if active else COLORS["panel"],
        )
        for widget in widgets:
            if isinstance(widget, tk.Canvas):
                widget.configure(background=background)
            elif isinstance(widget, tk.Label):
                widget.configure(background=background)

    def on_leave(_event: tk.Event) -> None:
        def update_hover() -> None:
            x = root.winfo_pointerx() - card.winfo_rootx()
            y = root.winfo_pointery() - card.winfo_rooty()
            state["hovered"] = 0 <= x < card.winfo_width() and 0 <= y < card.winfo_height()
            refresh()

        root.after_idle(update_hover)

    def activate(_event: Optional[tk.Event] = None) -> str:
        card.focus_set()
        command()
        return "break"

    card.bind("<FocusIn>", lambda _event: (state.update(focused=True), refresh()))
    card.bind("<FocusOut>", lambda _event: (state.update(focused=False), refresh()))
    card.bind("<Return>", activate)
    card.bind("<space>", activate)
    for widget in (card,) + widgets:
        widget.bind("<Enter>", lambda _event: (state.update(hovered=True), refresh()))
        widget.bind("<Leave>", on_leave)
        widget.bind("<Button-1>", activate)


def _build_tool_card(
    root: tk.Tk,
    parent: tk.Frame,
    app_name: str,
    description: str,
    families: Dict[str, str],
    row: int,
    column: int,
) -> None:
    card = tk.Frame(
        parent,
        background=COLORS["panel"],
        highlightbackground=COLORS["panel"],
        highlightthickness=1,
        takefocus=True,
        cursor="hand2",
    )
    card.grid(
        row=row,
        column=column,
        sticky="nsew",
        padx=(0, SPACING["sm"]) if column == 0 else (SPACING["sm"], 0),
        pady=(0, SPACING["md"]),
    )
    card.grid_columnconfigure(1, weight=1)

    icon = tk.Canvas(
        card,
        width=54,
        height=50,
        background=COLORS["panel"],
        highlightthickness=0,
        cursor="hand2",
    )
    icon.grid(
        row=0,
        column=0,
        rowspan=3,
        sticky="n",
        padx=(SPACING["md"], SPACING["sm"]),
        pady=(SPACING["md"], SPACING["sm"]),
    )
    _draw_icon(icon, app_name)

    title = tk.Label(
        card,
        text=app_name,
        background=COLORS["panel"],
        foreground=COLORS["ink"],
        font=font_spec(families, "text", FONT_SIZES["body"], "bold"),
        anchor="w",
        cursor="hand2",
    )
    title.grid(
        row=0,
        column=1,
        sticky="ew",
        padx=(0, SPACING["md"]),
        pady=(SPACING["md"], 0),
    )
    detail = tk.Label(
        card,
        text=description,
        background=COLORS["panel"],
        foreground=COLORS["forest"],
        font=font_spec(families, "text", FONT_SIZES["small"]),
        anchor="w",
        wraplength=124,
        cursor="hand2",
    )
    detail.grid(
        row=1,
        column=1,
        sticky="ew",
        padx=(0, SPACING["md"]),
    )
    open_label = tk.Label(
        card,
        text="OPEN",
        background=COLORS["panel"],
        foreground=COLORS["accent"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"], "bold"),
        anchor="e",
        cursor="hand2",
    )
    open_label.grid(
        row=2,
        column=1,
        sticky="ew",
        padx=(0, SPACING["md"]),
        pady=(SPACING["xs"], SPACING["md"]),
    )

    children = (icon, title, detail, open_label)
    _bind_clickable_card(
        root,
        card,
        children,
        lambda: launch_app(app_name, root),
    )


def _build_clock_panel(
    parent: tk.Frame,
    families: Dict[str, str],
    root: tk.Tk,
) -> None:
    panel = tk.Frame(
        parent,
        background=COLORS["forest"],
        padx=SPACING["md"],
        pady=SPACING["md"],
    )
    panel.grid(row=0, column=0, sticky="ew", pady=(0, SPACING["md"]))

    tk.Label(
        panel,
        text="LOCAL TIME",
        background=COLORS["forest"],
        foreground=COLORS["paper"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"], "bold"),
        anchor="w",
    ).pack(anchor="w")
    clock_text = tk.StringVar(panel)
    time_label = tk.Label(
        panel,
        textvariable=clock_text,
        background=COLORS["forest"],
        foreground=COLORS["paper"],
        font=font_spec(families, "text", FONT_SIZES["clock"], "bold"),
        anchor="w",
    )
    time_label.pack(anchor="w", pady=(SPACING["xs"], SPACING["md"]))
    ttk.Button(
        panel,
        text="OPEN CLOCK",
        style="LauncherAction.TButton",
        command=lambda: launch_app("Clock", root),
    ).pack(anchor="w")

    def update_time() -> None:
        now = datetime.datetime.now().astimezone()
        clock_text.set(now.strftime("%H:%M"))
        delay = max(1000, 60_000 - (now.second * 1000 + now.microsecond // 1000))
        root.after(delay, update_time)

    update_time()


def _build_calendar_panel(
    parent: tk.Frame,
    families: Dict[str, str],
    root: tk.Tk,
) -> None:
    today = datetime.date.today()
    panel = tk.Frame(
        parent,
        background=COLORS["panel"],
        padx=SPACING["md"],
        pady=SPACING["md"],
    )
    panel.grid(row=1, column=0, sticky="ew")
    tk.Label(
        panel,
        text="TODAY",
        background=COLORS["panel"],
        foreground=COLORS["forest"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"], "bold"),
        anchor="w",
    ).pack(anchor="w")
    tk.Label(
        panel,
        text=today.strftime("%d"),
        background=COLORS["panel"],
        foreground=COLORS["accent"],
        font=font_spec(families, "display", FONT_SIZES["display"], "bold"),
        anchor="w",
    ).pack(anchor="w", pady=(SPACING["xs"], 0))
    tk.Label(
        panel,
        text=today.strftime("%A, %B %Y"),
        background=COLORS["panel"],
        foreground=COLORS["ink"],
        font=font_spec(families, "text", FONT_SIZES["small"]),
        anchor="w",
    ).pack(anchor="w", pady=(0, SPACING["md"]))
    ttk.Button(
        panel,
        text="CALENDAR",
        style="LauncherQuiet.TButton",
        command=lambda: launch_app("Calendar", root),
    ).pack(anchor="w")


def create_main_window() -> tk.Tk:
    """Create the paper-and-ink home screen and its app shortcuts."""
    root = tk.Tk()
    root.title("Python Desktop Interface")
    root.geometry("1120x760")
    root.minsize(940, 620)
    try:
        settings = SettingsStore().load_settings()
    except (OSError, ValueError) as error:
        messagebox.showerror(
            "Preferences error",
            f"Could not load preferences:\n{error}",
            parent=root,
        )
        settings = AppSettings()
    set_active_theme(settings.theme)
    families = configure_theme(root)

    shell = tk.Frame(root, background=COLORS["paper"])
    shell.pack(fill="both", expand=True)
    shell.grid_columnconfigure(0, minsize=218)
    shell.grid_columnconfigure(1, weight=1)
    shell.grid_rowconfigure(0, weight=1)

    rail = tk.Frame(shell, background=COLORS["forest"], width=218)
    rail.grid(row=0, column=0, sticky="nsew")
    rail.grid_propagate(False)
    rail.grid_columnconfigure(0, weight=1)
    rail.grid_rowconfigure(3, weight=1)

    tk.Label(
        rail,
        text="PYTHON\nDESKTOP",
        background=COLORS["forest"],
        foreground=COLORS["paper"],
        font=font_spec(families, "display", FONT_SIZES["rail_brand"], "bold"),
        justify="left",
        anchor="w",
    ).grid(
        row=0,
        column=0,
        sticky="w",
        padx=SPACING["lg"],
        pady=(SPACING["xl"], SPACING["lg"]),
    )
    tk.Frame(rail, background=COLORS["panel"], height=1).grid(
        row=1,
        column=0,
        sticky="ew",
        padx=SPACING["lg"],
    )
    tk.Label(
        rail,
        text="A SMALL DESK FOR\nEVERYDAY WORK.",
        background=COLORS["forest"],
        foreground=COLORS["paper"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"], "bold"),
        justify="left",
        anchor="w",
    ).grid(
        row=2,
        column=0,
        sticky="nw",
        padx=SPACING["lg"],
        pady=(SPACING["lg"], 0),
    )
    tk.Label(
        rail,
        text="Six useful tools,\nready when you are.",
        background=COLORS["forest"],
        foreground=COLORS["paper"],
        font=font_spec(families, "text", FONT_SIZES["small"]),
        justify="left",
        anchor="w",
    ).grid(
        row=3,
        column=0,
        sticky="sw",
        padx=SPACING["lg"],
        pady=(0, SPACING["lg"]),
    )
    tk.Label(
        rail,
        text="TOOLS  /  06",
        background=COLORS["forest"],
        foreground=COLORS["paper"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"], "bold"),
        anchor="w",
    ).grid(
        row=4,
        column=0,
        sticky="sw",
        padx=SPACING["lg"],
        pady=(0, SPACING["xl"]),
    )

    workspace = tk.Frame(shell, background=COLORS["paper"])
    workspace.grid(row=0, column=1, sticky="nsew")
    workspace.grid_columnconfigure(0, weight=1)
    workspace.grid_rowconfigure(2, weight=1)

    header = tk.Frame(
        workspace,
        background=COLORS["paper"],
        padx=SPACING["page"],
        pady=SPACING["xl"],
    )
    header.grid(row=0, column=0, sticky="ew")
    tk.Label(
        header,
        text=datetime.date.today().strftime("%A  /  %d %B %Y").upper(),
        background=COLORS["paper"],
        foreground=COLORS["accent"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"], "bold"),
        anchor="w",
    ).pack(anchor="w")
    tk.Label(
        header,
        text="A few useful things.",
        background=COLORS["paper"],
        foreground=COLORS["ink"],
        font=font_spec(families, "display", FONT_SIZES["display"], "bold"),
        anchor="w",
    ).pack(anchor="w", pady=(SPACING["xs"], 0))
    tk.Label(
        header,
        text="Six small tools for everyday work.",
        background=COLORS["paper"],
        foreground=COLORS["forest"],
        font=font_spec(families, "text", FONT_SIZES["body"]),
        anchor="w",
    ).pack(anchor="w", pady=(SPACING["xs"], 0))

    divider = tk.Frame(workspace, background=COLORS["panel"], height=1)
    divider.grid(row=1, column=0, sticky="ew", padx=SPACING["page"])

    content = tk.Frame(
        workspace,
        background=COLORS["paper"],
        padx=SPACING["page"],
        pady=SPACING["lg"],
    )
    content.grid(row=2, column=0, sticky="nsew")
    content.grid_columnconfigure(0, weight=7, uniform="content")
    content.grid_columnconfigure(1, weight=3, uniform="content")
    content.grid_rowconfigure(1, weight=1)

    shelf = tk.Frame(content, background=COLORS["paper"])
    shelf.grid(row=0, column=0, rowspan=2, sticky="nsew")
    shelf.grid_columnconfigure(0, weight=1)
    shelf.grid_columnconfigure(1, weight=1)
    for row in (1, 2, 3):
        shelf.grid_rowconfigure(row, weight=1, uniform="tool_row")
    tk.Label(
        shelf,
        text="THE TOOL SHELF",
        background=COLORS["paper"],
        foreground=COLORS["forest"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"], "bold"),
        anchor="w",
    ).grid(
        row=0,
        column=0,
        columnspan=2,
        sticky="w",
        pady=(0, SPACING["md"]),
    )

    for index, (app_name, description) in enumerate(APPS):
        _build_tool_card(
            root,
            shelf,
            app_name,
            description,
            families,
            row=1 + index // 2,
            column=index % 2,
        )

    glance = tk.Frame(content, background=COLORS["paper"])
    glance.grid(
        row=0,
        column=1,
        rowspan=2,
        sticky="new",
        padx=(SPACING["md"], 0),
    )
    glance.grid_columnconfigure(0, weight=1)
    _build_clock_panel(glance, families, root)
    _build_calendar_panel(glance, families, root)

    footer = tk.Frame(
        workspace,
        background=COLORS["paper"],
        padx=SPACING["page"],
        pady=SPACING["lg"],
    )
    footer.grid(row=3, column=0, sticky="ew")
    tk.Frame(footer, background=COLORS["panel"], height=1).pack(fill="x")
    tk.Label(
        footer,
        text="PYTHON DESKTOP INTERFACE",
        background=COLORS["paper"],
        foreground=COLORS["forest"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"]),
        anchor="w",
    ).pack(anchor="w", pady=(SPACING["sm"], 0))

    return root


def main() -> None:
    create_main_window().mainloop()


if __name__ == "__main__":
    main()
