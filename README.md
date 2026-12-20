# PythonDestopInterface

## GUI framework decision

**Decision: use Tkinter.** The planned applications are lightweight desktop utilities, so Tkinter's Python-standard-library availability and built-in widgets are a better fit than adding the PySide dependency.

Tkinter supports the planned interface:

- `Tk` provides the main application window; `Toplevel` supports separate app windows.
- `ttk` provides layout containers, buttons, labels, inputs, and `Treeview` for the file manager.
- `Text` supports notes, while a calendar view can be composed from standard frame and button widgets.
- Standard dialogs support file selection and settings interactions.

**Validation:** The Tkinter interface has been exercised with runtime smoke tests using the configured Python environment.

## Running the application

Run `python Main.py` (or `py Main.py` on Windows) to open the resizable desktop home screen. Select a shortcut to open its app window; use Home or close that window to return. The calculator supports basic arithmetic, Calendar and Clock are interactive, and Notes loads, saves, and deletes notes in `Data/Notes.json`. Settings saves clock and calendar preferences to `Data/Settings.json`; File Manager remains a placeholder.

## Appearance

The interface uses Tkinter with a shared paper-and-ink theme. Adjust colors, typography, and spacing in `theme.py`; bundled Fraunces and DM Sans fonts are in `Assets/Fonts` with their SIL Open Font License files.

The Settings app saves either the Paper or Night color theme alongside clock and calendar preferences. Restart the desktop after changing themes to apply the new palette.

