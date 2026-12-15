import tkinter as tk

from Core.window_manager import create_application_window


def open_app(parent: tk.Misc) -> tk.Toplevel:
    return create_application_window(parent, "File Manager")