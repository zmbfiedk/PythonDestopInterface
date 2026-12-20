import os
from pathlib import Path
import sys


APP_NAME = "PythonDesktopInterface"


def get_data_directory() -> Path:
    """Return the writable directory for user settings and notes."""
    if not getattr(sys, "frozen", False):
        return Path(__file__).resolve().parents[1] / "Data"

    if sys.platform == "win32":
        root = Path(
            os.environ.get(
                "APPDATA",
                str(Path.home() / "AppData" / "Roaming"),
            )
        )
    else:
        root = Path(
            os.environ.get(
                "XDG_DATA_HOME",
                str(Path.home() / ".local" / "share"),
            )
        )
    return root / APP_NAME
