import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from Core.notes_store import Note, NotesStore
from Core.window_manager import create_application_window
from theme import (
    COLORS,
    FONT_SIZES,
    SPACING,
    font_spec,
    load_font_families,
)


class NotesPanel:
    """Create, select, edit, save, and delete notes."""

    def __init__(self, parent: ttk.Frame, store: Optional[NotesStore] = None):
        self.parent = parent
        self.store = store or NotesStore()
        self.notes = []
        self.notes_by_id = {}
        self.current_note_id = None
        self.title = tk.StringVar(parent, value="Untitled note")
        self.status = tk.StringVar(parent, value="Select a note or create a new one.")
        self._build(parent)
        self._load_notes()

    def _build(self, parent: ttk.Frame) -> None:
        families = load_font_families(parent)
        style = ttk.Style(parent)
        style.configure(
            "NotesTitle.TEntry",
            font=font_spec(
                families, "text", FONT_SIZES["notes_title"], "bold"
            ),
            padding=SPACING["sm"],
        )

        parent.columnconfigure(0, weight=1, minsize=150)
        parent.columnconfigure(1, weight=3)
        parent.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(parent)
        sidebar.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, SPACING["md"]),
        )
        sidebar.columnconfigure(0, weight=1)
        sidebar.rowconfigure(1, weight=1)
        ttk.Label(
            sidebar,
            text="Saved notes",
            style="AppBody.TLabel",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, SPACING["sm"]),
        )

        self.notes_list = ttk.Treeview(
            sidebar,
            columns=("title",),
            show="headings",
            selectmode="browse",
            height=5,
        )
        self.notes_list.heading("title", text="Title")
        self.notes_list.column("title", anchor="w", stretch=True, width=150)
        self.notes_list.grid(row=1, column=0, sticky="nsew")
        self.notes_list.bind("<<TreeviewSelect>>", self._on_note_selected)
        list_scrollbar = ttk.Scrollbar(
            sidebar,
            orient="vertical",
            command=self.notes_list.yview,
        )
        list_scrollbar.grid(row=1, column=1, sticky="ns")
        self.notes_list.configure(yscrollcommand=list_scrollbar.set)
        ttk.Button(
            sidebar,
            text="New note",
            command=self._new_note,
        ).grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(SPACING["sm"], 0),
        )

        editor = ttk.Frame(parent)
        editor.grid(row=0, column=1, sticky="nsew")
        editor.columnconfigure(0, weight=1)
        editor.rowconfigure(2, weight=1)

        toolbar = ttk.Frame(editor)
        toolbar.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, SPACING["sm"]),
        )
        toolbar.columnconfigure(2, weight=1)
        ttk.Button(
            toolbar,
            text="Save note",
            command=self._save_note,
        ).grid(row=0, column=0)
        self.delete_button = ttk.Button(
            toolbar,
            text="Delete note",
            command=self._delete_note,
            state="disabled",
        )
        self.delete_button.grid(row=0, column=1, padx=(SPACING["sm"], 0))
        ttk.Label(
            toolbar,
            textvariable=self.status,
            style="AppBody.TLabel",
        ).grid(row=0, column=2, sticky="e")

        ttk.Entry(
            editor,
            textvariable=self.title,
            style="NotesTitle.TEntry",
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, SPACING["sm"]),
        )

        text_frame = ttk.Frame(editor)
        text_frame.grid(row=2, column=0, sticky="nsew")
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        self.text = tk.Text(
            text_frame,
            wrap="word",
            undo=True,
            font=font_spec(families, "text", FONT_SIZES["notes_body"]),
            padx=SPACING["md"],
            pady=SPACING["md"],
            relief="solid",
            borderwidth=1,
            background=COLORS["paper"],
            foreground=COLORS["ink"],
            insertbackground=COLORS["accent"],
            selectbackground=COLORS["forest"],
            selectforeground=COLORS["paper"],
        )
        self.text.grid(row=0, column=0, sticky="nsew")
        ttk.Button(
            editor,
            text="Clear text",
            command=self._clear_text,
        ).grid(
            row=3,
            column=0,
            sticky="e",
            pady=(SPACING["sm"], 0),
        )
        text_frame.grid_rowconfigure(0, weight=1)
        editor.rowconfigure(2, weight=1)

    def _load_notes(self) -> None:
        try:
            self.notes = self.store.load_notes()
        except (OSError, ValueError) as error:
            self.notes = []
            self.notes_by_id = {}
            self._refresh_note_list()
            self._show_storage_error("load", error)
            return

        self.notes_by_id = {note.id: note for note in self.notes}
        self._refresh_note_list()
        if self.notes:
            note = self.notes[0]
            self.notes_list.selection_set(note.id)
            self.notes_list.focus(note.id)
            self._show_note(note)
            self.status.set("Saved notes loaded.")
        else:
            self._new_note()
            self.status.set("No saved notes.")

    def _refresh_note_list(self, selected_id: Optional[str] = None) -> None:
        current_items = self.notes_list.get_children()
        if current_items:
            self.notes_list.delete(*current_items)
        for note in self.notes:
            self.notes_list.insert(
                "",
                "end",
                iid=note.id,
                values=(note.title,),
            )
        if selected_id in self.notes_by_id:
            self.notes_list.selection_set(selected_id)
            self.notes_list.focus(selected_id)
            self.notes_list.see(selected_id)

    def _on_note_selected(self, event: tk.Event) -> None:
        selection = self.notes_list.selection()
        if not selection:
            return
        note = self.notes_by_id.get(selection[0])
        if note is None:
            self.status.set("The selected note could not be loaded.")
            self._load_notes()
            return
        self._show_note(note)

    def _show_note(self, note: Note) -> None:
        self.current_note_id = note.id
        self.title.set(note.title)
        self.text.delete("1.0", "end")
        self.text.insert("1.0", note.content)
        self.delete_button.state(["!disabled"])
        self.status.set("Editing saved note.")

    def _new_note(self) -> None:
        self.current_note_id = None
        self.title.set("Untitled note")
        self.text.delete("1.0", "end")
        selection = self.notes_list.selection()
        if selection:
            self.notes_list.selection_remove(*selection)
        self.delete_button.state(["disabled"])
        self.status.set("New draft.")

    def _clear_text(self) -> None:
        self.text.delete("1.0", "end")
        self.status.set("Text cleared; save to keep this change.")

    def _save_note(self) -> None:
        title = self.title.get().strip() or "Untitled note"
        content = self.text.get("1.0", "end-1c")
        try:
            note = self.store.save_note(self.current_note_id, title, content)
        except (OSError, ValueError) as error:
            self._show_storage_error("save", error)
            return

        self.title.set(note.title)
        self.current_note_id = note.id
        for index, saved_note in enumerate(self.notes):
            if saved_note.id == note.id:
                self.notes[index] = note
                break
        else:
            self.notes.append(note)
        self.notes_by_id[note.id] = note
        self._refresh_note_list(note.id)
        self._show_note(note)
        self.status.set("Note saved.")

    def _delete_note(self) -> None:
        note_id = self.current_note_id
        if note_id is None:
            return

        note = self.notes_by_id.get(note_id)
        if note is None:
            self.status.set("The selected note could not be found.")
            self._load_notes()
            return
        if not messagebox.askyesno(
            "Delete note",
            f"Delete '{note.title}'? This cannot be undone.",
            parent=self.parent.winfo_toplevel(),
        ):
            return

        try:
            deleted = self.store.delete_note(note_id)
        except (OSError, ValueError) as error:
            self._show_storage_error("delete", error)
            return
        if not deleted:
            self.status.set("The saved note could not be found.")
            self._load_notes()
            return

        self.notes = [saved_note for saved_note in self.notes if saved_note.id != note_id]
        self.notes_by_id.pop(note_id, None)
        self._refresh_note_list()
        self._new_note()
        self.status.set("Note deleted.")

    def _show_storage_error(self, action: str, error: Exception) -> None:
        self.status.set(f"Could not {action} notes.")
        messagebox.showerror(
            "Notes storage error",
            f"Could not {action} notes:\n{error}",
            parent=self.parent.winfo_toplevel(),
        )


def build_notes_panel(parent: ttk.Frame) -> None:
    NotesPanel(parent)


def open_app(parent: tk.Misc) -> tk.Toplevel:
    return create_application_window(parent, "Notes", build_notes_panel)
