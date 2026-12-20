from dataclasses import dataclass
import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional, Tuple

from Core.window_manager import create_application_window
from theme import COLORS, SPACING


VirtualPath = Tuple[str, ...]


@dataclass(frozen=True)
class VirtualEntry:
    name: str
    kind: str
    size: str
    modified: str
    target_path: Optional[VirtualPath] = None
    app_name: Optional[str] = None


VIRTUAL_WORKSPACE: Dict[VirtualPath, Tuple[VirtualEntry, ...]] = {
    (): (
        VirtualEntry("Applications", "Folder", "—", "Built in", ("Applications",)),
        VirtualEntry("Documents", "Folder", "—", "Today", ("Documents",)),
        VirtualEntry("Downloads", "Folder", "—", "Yesterday", ("Downloads",)),
        VirtualEntry("Welcome.txt", "Sample file", "1.2 KB", "Today"),
    ),
    ("Applications",): tuple(
        VirtualEntry(name, "Application", "Built in", "Ready", app_name=name)
        for name in (
            "Calculator",
            "Calendar",
            "Clock",
            "File Manager",
            "Games",
            "Notes",
            "Pong",
            "Settings",
            "Snake",
            "Car Game",
        )
    ),
    ("Documents",): (
        VirtualEntry("Meeting notes.txt", "Sample file", "2.4 KB", "Today"),
        VirtualEntry("Reading list.txt", "Sample file", "860 B", "Yesterday"),
        VirtualEntry("Weekly plan.md", "Sample file", "1.1 KB", "18 Dec 2026"),
    ),
    ("Downloads",): (
        VirtualEntry("Sample report.pdf", "Sample file", "124 KB", "Yesterday"),
        VirtualEntry("Table template.xlsx", "Sample file", "18 KB", "18 Dec 2026"),
    ),
}


def list_virtual_directory(path: VirtualPath) -> Tuple[VirtualEntry, ...]:
    """Return only the sample items defined for a virtual workspace folder."""
    entries = VIRTUAL_WORKSPACE.get(path)
    if entries is None:
        raise ValueError("That folder is not in the demo workspace.")

    kind_order = {"Folder": 0, "Application": 1, "Sample file": 2}
    return tuple(
        sorted(entries, key=lambda entry: (kind_order[entry.kind], entry.name.casefold()))
    )


def _format_location(path: VirtualPath) -> str:
    if not path:
        return "Workspace"
    return "Workspace / " + " / ".join(path)


def _parse_location(location: str) -> Optional[VirtualPath]:
    parts = tuple(
        part.strip()
        for part in location.replace("\\", "/").split("/")
        if part.strip()
    )
    if parts and parts[0].casefold() == "workspace":
        parts = parts[1:]

    for candidate in VIRTUAL_WORKSPACE:
        if tuple(part.casefold() for part in candidate) == tuple(
            part.casefold() for part in parts
        ):
            return candidate
    return None


class FileManagerPanel:
    """Browse sample folders and launch the desktop's built-in apps."""

    def __init__(self, parent: ttk.Frame):
        self.parent = parent
        self.current_path: VirtualPath = ()
        self.path_text = tk.StringVar(parent, value=_format_location(()))
        self.status = tk.StringVar(parent, value="")
        self.entries_by_id: Dict[str, VirtualEntry] = {}
        self._build(parent)
        self._refresh()

    def _build(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(2, weight=1)

        toolbar = ttk.Frame(parent)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, SPACING["sm"]))
        toolbar.columnconfigure(2, weight=1)
        self.up_button = ttk.Button(
            toolbar,
            text="Up",
            style="LauncherQuiet.TButton",
            command=self._go_up,
        )
        self.up_button.grid(row=0, column=0, padx=(0, SPACING["xs"]))
        ttk.Button(
            toolbar,
            text="Refresh",
            style="LauncherQuiet.TButton",
            command=self._refresh,
        ).grid(row=0, column=1, padx=(0, SPACING["sm"]))
        self.path_entry = ttk.Entry(toolbar, textvariable=self.path_text)
        self.path_entry.grid(row=0, column=2, sticky="ew")
        self.path_entry.bind("<Return>", self._go_to_path)
        ttk.Button(
            toolbar,
            text="Go",
            command=self._go_to_path,
        ).grid(row=0, column=3, padx=(SPACING["xs"], 0))

        ttk.Label(
            parent,
            textvariable=self.status,
            style="AppBody.TLabel",
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", pady=(0, SPACING["xs"]))

        listing = ttk.Frame(parent)
        listing.grid(row=2, column=0, sticky="nsew")
        listing.columnconfigure(0, weight=1)
        listing.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            listing,
            columns=("name", "kind", "size", "modified"),
            show="headings",
            selectmode="browse",
        )
        self.tree.heading("name", text="Name")
        self.tree.heading("kind", text="Type")
        self.tree.heading("size", text="Size")
        self.tree.heading("modified", text="Modified")
        self.tree.column("name", anchor="w", width=260, minwidth=110, stretch=True)
        self.tree.column("kind", anchor="w", width=96, minwidth=76, stretch=False)
        self.tree.column("size", anchor="e", width=82, minwidth=65, stretch=False)
        self.tree.column(
            "modified",
            anchor="w",
            width=112,
            minwidth=90,
            stretch=False,
        )
        self.tree.tag_configure("folder", foreground=COLORS["forest"])
        self.tree.tag_configure("application", foreground=COLORS["accent"])
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<Double-1>", self._open_row)
        self.tree.bind("<Return>", self._open_selection)

        scrollbar = ttk.Scrollbar(
            listing,
            orient="vertical",
            command=self.tree.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

    def _refresh(self) -> None:
        self._clear_entries()
        try:
            entries = list_virtual_directory(self.current_path)
        except ValueError as error:
            self.status.set(str(error))
            return

        for entry in entries:
            item_id = self.tree.insert(
                "",
                "end",
                values=(entry.name, entry.kind, entry.size, entry.modified),
                tags=(entry.kind.casefold().replace(" ", "_"),),
            )
            self.entries_by_id[item_id] = entry

        self.path_text.set(_format_location(self.current_path))
        self._update_up_button()
        if entries:
            self.status.set(
                f"{len(entries)} sample items. No files on your device are accessed."
            )
        else:
            self.status.set("This sample folder is empty.")

    def _clear_entries(self) -> None:
        children = self.tree.get_children()
        if children:
            self.tree.delete(*children)
        self.entries_by_id.clear()

    def _navigate_to(self, path: VirtualPath) -> None:
        if path not in VIRTUAL_WORKSPACE:
            self.status.set("That folder is not in the demo workspace.")
            return
        self.current_path = path
        self._refresh()

    def _go_to_path(self, _event: Optional[tk.Event] = None) -> str:
        path = _parse_location(self.path_text.get())
        if path is None:
            self.status.set("Enter a folder path from the demo workspace.")
        else:
            self._navigate_to(path)
        return "break"

    def _go_up(self) -> None:
        if not self.current_path:
            self.status.set("You are already at the top of the demo workspace.")
            return
        self._navigate_to(self.current_path[:-1])

    def _update_up_button(self) -> None:
        state = "disabled" if not self.current_path else "normal"
        self.up_button.configure(state=state)

    def _open_row(self, event: tk.Event) -> None:
        item_id = self.tree.identify_row(event.y)
        if item_id:
            self._open_entry(item_id)

    def _open_selection(self, _event: Optional[tk.Event] = None) -> str:
        selection = self.tree.selection()
        if selection:
            self._open_entry(selection[0])
        return "break"

    def _open_entry(self, item_id: str) -> None:
        entry = self.entries_by_id.get(item_id)
        if entry is None:
            return
        if entry.target_path is not None:
            self._navigate_to(entry.target_path)
        elif entry.app_name is not None:
            self.status.set(f"Opening {entry.app_name}.")
            from Core.app_manager import launch_app

            launch_app(entry.app_name, self.parent.winfo_toplevel())
        else:
            self.status.set(
                "This is a sample file; it is not stored on your device."
            )


def build_file_manager_panel(parent: ttk.Frame) -> None:
    FileManagerPanel(parent)


def open_app(parent: tk.Misc) -> tk.Toplevel:
    return create_application_window(
        parent,
        "File Manager",
        build_file_manager_panel,
    )
