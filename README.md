# PythonDestopInterface

## GUI framework decision

**Decision: use Tkinter.** The planned applications are lightweight desktop utilities, so Tkinter's Python-standard-library availability and built-in widgets are a better fit than adding the PySide dependency.

Tkinter supports the planned interface:

- `Tk` provides the main application window; `Toplevel` supports separate app windows.
- `ttk` provides layout containers, buttons, labels, inputs, and `Treeview` for the file manager.
- `Text` supports notes, while a calendar view can be composed from standard frame and button widgets.
- Standard dialogs support file selection and settings interactions.

**Validation:** Tkinter could not be checked in this environment because neither `python` nor the `py` launcher is available on `PATH`. Run the application after installing Python with Tkinter to verify the UI.

## Running the application

Run `python Main.py` (or `py Main.py` on Windows) to open the resizable desktop home screen. Select a shortcut to open its app window; use Home or close that window to return. The calculator supports basic arithmetic; the other applications are placeholders.

