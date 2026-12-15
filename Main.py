import tkinter as tk
from tkinter import ttk

from Core.app_manager import launch_app
from Core.shortcut_icons import draw_shortcut_icon


def create_main_window():
    """Create and configure the application's main window."""
    root = tk.Tk()
    root.title("Python Desktop Interface")
    root.geometry("1000x700")
    root.minsize(640, 480)
    root.resizable(True, True)
    root.configure(background="#0f172a")

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Desktop.TFrame", background="#0f172a")
    style.configure("Header.TLabel", background="#0f172a", foreground="#f8fafc")
    style.configure("Eyebrow.TLabel", background="#0f172a", foreground="#94a3b8")
    style.configure("Footer.TLabel", background="#111c32", foreground="#cbd5e1", padding=12)
    style.configure("ShortcutCard.TFrame", background="#1e293b")
    style.configure(
        "Shortcut.TButton",
        background="#1e293b",
        foreground="#f8fafc",
        font=("TkDefaultFont", 12, "bold"),
        padding=(10, 10),
        relief="flat",
        anchor="center",
    )
    style.map(
        "Shortcut.TButton",
        background=[("active", "#334155"), ("pressed", "#475569")],
        foreground=[("disabled", "#94a3b8")],
    )

    content = ttk.Frame(root, style="Desktop.TFrame", padding=(40, 32, 40, 20))
    content.pack(fill="both", expand=True)
    content.columnconfigure(0, weight=1)
    content.rowconfigure(2, weight=1)

    ttk.Label(
        content,
        text="PYTHON DESKTOP",
        style="Eyebrow.TLabel",
        font=("TkDefaultFont", 9, "bold"),
    ).grid(row=0, column=0, sticky="w")
    ttk.Label(
        content,
        text="Your workspace",
        style="Header.TLabel",
        font=("TkDefaultFont", 24, "bold"),
    ).grid(row=1, column=0, sticky="w", pady=(6, 24))

    shortcuts = (
        ("Calculator", "#38bdf8"),
        ("Calendar", "#a78bfa"),
        ("Clock", "#fbbf24"),
        ("Notes", "#34d399"),
        ("Settings", "#fb7185"),
        ("File Manager", "#60a5fa"),
    )
    shortcut_grid = ttk.Frame(content, style="Desktop.TFrame")
    shortcut_grid.grid(row=2, column=0, sticky="nsew")
    for column in range(3):
        shortcut_grid.columnconfigure(column, weight=1, uniform="shortcut")
    for row in range(2):
        shortcut_grid.rowconfigure(row, weight=1, uniform="shortcut")

    for index, (name, color) in enumerate(shortcuts):
        tile = ttk.Frame(
            shortcut_grid,
            style="ShortcutCard.TFrame",
            padding=(12, 10),
        )
        tile.grid(
            row=index // 3,
            column=index % 3,
            sticky="nsew",
            padx=8,
            pady=8,
        )
        tile.columnconfigure(0, weight=1)
        tile.rowconfigure(0, weight=1)

        icon = tk.Canvas(
            tile,
            width=56,
            height=56,
            background="#1e293b",
            highlightthickness=0,
            cursor="hand2",
        )
        icon.grid(row=0, column=0, pady=(2, 8))
        draw_shortcut_icon(icon, name, color)
        icon.bind(
            "<Button-1>",
            lambda event, app_name=name: launch_app(app_name, root),
        )

        button = ttk.Button(
            tile,
            text=name,
            style="Shortcut.TButton",
            command=lambda app_name=name: launch_app(app_name, root),
        )
        button.grid(row=1, column=0, sticky="ew")

    ttk.Label(
        root,
        text="6 shortcuts  ·  Select an app to get started",
        style="Footer.TLabel",
        anchor="w",
    ).pack(fill="x", side="bottom")

    return root


def main():
    create_main_window().mainloop()


if __name__ == "__main__":
    main()
