# Python Desktop Interface

A small desktop workspace containing everyday utilities in separate windows. The home screen provides a clock and monthly calendar at a glance, with shortcuts to Calculator, Calendar, Clock, Notes, File Manager, Settings, and a Games hub.

The interface is built with Python's standard-library Tkinter and themed `ttk` widgets. It uses a paper-and-ink visual style with bundled Fraunces and DM Sans fonts.

## How the project fits together

```mermaid
flowchart LR
    User[User] --> Main["Main.py<br/>Desktop and shortcuts"]
    Main --> Manager["Core/app_manager.py<br/>Opens selected app"]
    Manager --> Apps["Apps/<br/>Calculator · Calendar · Clock<br/>Notes · File Manager · Settings · Games"]
    Apps --> Window["Core/window_manager.py<br/>Shared app window"]
    Window --> Navigation["Core/navigation.py<br/>Home action"]
    Apps --> Stores["Core/notes_store.py<br/>Core/settings_store.py"]
    Stores --> Paths["Core/app_paths.py"]
    Paths --> SourceData["Data/<br/>Source run"]
    Paths --> UserData["%APPDATA%<br/>Packaged Windows app"]
    Main --> Theme["theme.py<br/>Colors, fonts, ttk styles"]
    Window --> Theme
    Theme --> Fonts["Assets/Fonts/<br/>Fraunces · DM Sans"]

    classDef shell fill:#E8E0D0,stroke:#3D5142,color:#242D27
    classDef apps fill:#F2EBDD,stroke:#B74E35,color:#242D27
    classDef data fill:#303B34,stroke:#D98967,color:#F2EBDD
    class Main,Manager,Window,Navigation,Theme shell
    class Apps,Fonts apps
    class Stores,Paths,SourceData,UserData data
```

## Requirements

- Windows is the supported and tested desktop environment.
- Python 3.15 with Tkinter. The project was tested with Python 3.15.3 and Tk 9.0.
- No third-party packages are needed to run from source. PyInstaller is only needed to create the Windows executable.

When installing Python on Windows, include Tcl/Tk (the Python installer normally enables it). Check that Tkinter is available with:

```powershell
py -3.15 -c "import tkinter; print(tkinter.TkVersion)"
```

## Run from source

1. Download or clone this repository and open a terminal in the project directory.
2. Start the desktop:

   ```powershell
   py -3.15 Main.py
   ```

   If your Python 3.15 executable is not registered with the Windows `py` launcher, replace `py -3.15` with the path to that Python executable.
3. Select an app shortcut on the home screen. Use **Home** in an app window, or close the window, to return to the desktop.

No runtime `pip install` step is required. To run the test suite:

```powershell
py -3.15 -m unittest discover -v
```

## Applications

- **Calculator** — basic decimal arithmetic with addition, subtraction, multiplication, and division.
- **Calendar** — browse months and highlight today. Choose Monday or Sunday as the first weekday in Settings.
- **Clock** — shows local time and date, with 12- or 24-hour formatting and an optional seconds display.
- **Notes** — create, edit, save, and delete notes stored as JSON.
- **File Manager** — browse a built-in sample workspace and launch the other desktop apps from its Applications folder. It does not scan or open files on the computer.
- **Settings** — choose the Paper or Night theme, clock format, seconds visibility, and calendar week start.
- **Games** — play Snake with the arrow keys, Pong with W/S, or steer the car game with the left/right arrows. Use Home to return to the hub; game timers and key bindings are cleared when a game window closes.

## Project layout

```text
Main.py                    Desktop launcher and home screen
theme.py                   Shared colors, fonts, spacing, and ttk styles
Apps/                      Calculator, Calendar, Clock, Notes, Settings, File Manager, Games
Core/                      App windows, navigation, settings/notes storage, app paths
Assets/Fonts/              Bundled Fraunces and DM Sans fonts and OFL licenses
Data/                      Source-run Notes.json and Settings.json
tests/                     Unit tests for storage, app paths, and the sample workspace
PythonDesktopInterface.spec PyInstaller configuration for the Windows build
requirements-build.txt     Pinned build-only dependency
```

The launcher is `Main.py`. Each app is implemented under `Apps/`; shared window chrome, navigation, app launching, and persistence helpers are in `Core/`. Edit `theme.py` to adjust the visual tokens used across screens.

## Build the Windows application

Create the one-folder executable using Python 3.15. The virtual environment keeps build packages separate from the system Python installation:

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm PythonDesktopInterface.spec
```

The build output is `dist\PythonDesktopInterface\PythonDesktopInterface.exe`. Keep the entire `dist\PythonDesktopInterface` folder together when moving or distributing the app; the folder contains the bundled Python/Tk runtime and fonts. To distribute it as an archive, zip that folder as a whole.

## Data and limitations

- When running from source, notes and preferences are stored in `Data/Notes.json` and `Data/Settings.json`.
- The packaged Windows app stores them in `%APPDATA%\PythonDesktopInterface`, so it does not need write access to its installation folder.
- Changing the color theme takes effect after restarting the desktop. Clock and calendar preferences apply when those app windows are reopened.
- The File Manager is intentionally a demo browser: its folders and files are sample entries held in memory, not real disk files.
- The Calendar displays dates only; it does not manage appointments. The Calculator is a basic four-operation calculator, not a scientific calculator.
- The Windows executable is a folder-based build, not an installer. There is no automatic updater or cloud synchronization.

## Appearance and fonts

Colors, typography, spacing, and ttk styles are centralized in `theme.py`. The bundled font files and their SIL Open Font License texts are in `Assets/Fonts/`.

The two palettes share the same five roles; the diagrams use the actual theme colors:

```mermaid
flowchart LR
    subgraph Paper["Paper theme"]
        direction LR
        paper["Paper<br/>#F2EBDD"]
        panel["Panel<br/>#E8E0D0"]
        ink["Ink<br/>#242D27"]
        forest["Forest<br/>#3D5142"]
        accent["Accent<br/>#B74E35"]
    end
    subgraph Night["Night theme"]
        direction LR
        nightPaper["Paper<br/>#202823"]
        nightPanel["Panel<br/>#303B34"]
        nightInk["Ink<br/>#F2EBDD"]
        nightForest["Forest<br/>#405949"]
        nightAccent["Accent<br/>#D98967"]
    end
    style paper fill:#F2EBDD,color:#242D27,stroke:#B74E35
    style panel fill:#E8E0D0,color:#242D27,stroke:#3D5142
    style ink fill:#242D27,color:#F2EBDD,stroke:#B74E35
    style forest fill:#3D5142,color:#F2EBDD,stroke:#242D27
    style accent fill:#B74E35,color:#F2EBDD,stroke:#242D27
    style nightPaper fill:#202823,color:#F2EBDD,stroke:#D98967
    style nightPanel fill:#303B34,color:#F2EBDD,stroke:#D98967
    style nightInk fill:#F2EBDD,color:#242D27,stroke:#405949
    style nightForest fill:#405949,color:#F2EBDD,stroke:#D98967
    style nightAccent fill:#D98967,color:#202823,stroke:#F2EBDD
```
