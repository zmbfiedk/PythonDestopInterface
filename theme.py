"""Shared visual tokens and ttk styling for the desktop."""

import ctypes
import sys
from pathlib import Path
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Dict, Tuple


THEMES = {
    "Paper": {
        "paper": "#F2EBDD",
        "panel": "#E8E0D0",
        "ink": "#242D27",
        "forest": "#3D5142",
        "accent": "#B74E35",
    },
    "Night": {
        "paper": "#202823",
        "panel": "#303B34",
        "ink": "#F2EBDD",
        "forest": "#405949",
        "accent": "#D98967",
    },
}
THEME_NAMES = tuple(THEMES)
ACTIVE_THEME = "Paper"
COLORS = dict(THEMES[ACTIVE_THEME])

FONT_FALLBACKS = {
    "display": ("Georgia", "Times New Roman"),
    "text": ("Segoe UI", "Arial"),
    "mono": ("Consolas", "Courier New"),
}

FONT_SIZES = {
    "tiny": 9,
    "small": 10,
    "body": 12,
    "heading": 18,
    "display": 34,
    "clock": 30,
    "app_title": 16,
    "calculator_button": 14,
    "calculator_utility": 12,
    "calculator_display": 24,
    "clock_caption": 10,
    "clock_display": 40,
    "clock_date": 14,
    "calendar_month": 18,
    "calendar_weekday": 10,
    "calendar_day": 11,
    "notes_title": 14,
    "notes_body": 12,
    "rail_brand": 25,
}

SPACING = {
    "xxs": 1,
    "xs": 4,
    "sm": 8,
    "md": 14,
    "lg": 22,
    "xl": 36,
    "page": 42,
    "app_page": 16,
    "app_gap": 10,
}

RADII = {
    "panel": 0,
    "control": 0,
}

_FONT_FILES = (
    Path(__file__).parent / "Assets" / "Fonts" / "Fraunces.ttf",
    Path(__file__).parent / "Assets" / "Fonts" / "DM-Sans.ttf",
)


def set_active_theme(name: str) -> None:
    """Select one of the bundled palettes for subsequently built windows."""
    if name not in THEMES:
        raise ValueError(f"Unknown theme: {name}")
    global ACTIVE_THEME
    ACTIVE_THEME = name
    COLORS.clear()
    COLORS.update(THEMES[name])


def _register_private_fonts(root: tk.Misc) -> None:
    if sys.platform != "win32":
        return

    owner = root._root()
    if getattr(owner, "_private_theme_fonts", None) is not None:
        return

    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
    add_font = gdi32.AddFontResourceExW
    add_font.argtypes = (ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_void_p)
    add_font.restype = ctypes.c_int
    remove_font = gdi32.RemoveFontResourceExW
    remove_font.argtypes = (ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_void_p)
    remove_font.restype = ctypes.c_int

    registered = []
    for path in _FONT_FILES:
        if path.is_file() and add_font(str(path), 0x10, None):
            registered.append(path)

    setattr(owner, "_private_theme_fonts", registered)
    if registered:
        def release_fonts(event: tk.Event) -> None:
            if event.widget is not owner:
                return
            for path in registered:
                remove_font(str(path), 0x10, None)

        owner.bind("<Destroy>", release_fonts, add="+")


def _choose_family(
    families: Dict[str, str],
    preferred: str,
    fallbacks: Tuple[str, ...],
    default: str,
) -> str:
    for key, family in families.items():
        if key.startswith(preferred.casefold()):
            return family
    for fallback in fallbacks:
        if fallback.casefold() in families:
            return families[fallback.casefold()]
    return default


def load_font_families(root: tk.Misc) -> Dict[str, str]:
    """Load bundled fonts for this process and return available font families."""
    _register_private_fonts(root)
    families = {family.casefold(): family for family in tkfont.families(root)}
    default_family = tkfont.nametofont("TkDefaultFont", root=root).actual("family")
    return {
        "display": _choose_family(
            families, "Fraunces", FONT_FALLBACKS["display"], default_family
        ),
        "text": _choose_family(
            families, "DM Sans", FONT_FALLBACKS["text"], default_family
        ),
        "mono": _choose_family(
            families, "Consolas", FONT_FALLBACKS["mono"], default_family
        ),
    }


def font_spec(
    families: Dict[str, str],
    role: str,
    size: int,
    weight: str = "normal",
) -> Tuple[str, int, str]:
    return families[role], size, weight


def configure_theme(root: tk.Misc) -> Dict[str, str]:
    """Apply the shared paper-and-ink theme and return resolved font families."""
    families = load_font_families(root)
    root.configure(background=COLORS["paper"])

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        ".",
        background=COLORS["paper"],
        foreground=COLORS["ink"],
        font=font_spec(families, "text", FONT_SIZES["body"]),
    )
    style.configure("TFrame", background=COLORS["paper"])
    style.configure(
        "TLabel",
        background=COLORS["paper"],
        foreground=COLORS["ink"],
    )
    style.configure(
        "TButton",
        background=COLORS["panel"],
        foreground=COLORS["ink"],
        padding=(SPACING["sm"], SPACING["xs"]),
        relief="flat",
        borderwidth=0,
        focusthickness=1,
        focuscolor=COLORS["accent"],
    )
    style.map(
        "TButton",
        background=[
            ("pressed", COLORS["accent"]),
            ("active", COLORS["forest"]),
            ("disabled", COLORS["panel"]),
        ],
        foreground=[
            ("pressed", COLORS["paper"]),
            ("active", COLORS["paper"]),
            ("disabled", COLORS["forest"]),
        ],
    )
    style.configure(
        "TEntry",
        fieldbackground=COLORS["paper"],
        foreground=COLORS["ink"],
        insertcolor=COLORS["accent"],
        padding=SPACING["sm"],
        bordercolor=COLORS["panel"],
        lightcolor=COLORS["panel"],
        darkcolor=COLORS["panel"],
    )
    style.configure(
        "TCombobox",
        fieldbackground=COLORS["paper"],
        background=COLORS["panel"],
        foreground=COLORS["ink"],
        padding=SPACING["sm"],
        arrowcolor=COLORS["forest"],
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", COLORS["paper"])],
        selectbackground=[("readonly", COLORS["panel"])],
        selectforeground=[("readonly", COLORS["ink"])],
    )
    style.configure(
        "TCheckbutton",
        background=COLORS["paper"],
        foreground=COLORS["ink"],
        indicatorcolor=COLORS["paper"],
        padding=SPACING["xs"],
    )
    style.map(
        "TCheckbutton",
        background=[("active", COLORS["paper"])],
        indicatorcolor=[("selected", COLORS["accent"])],
    )
    style.configure(
        "TRadiobutton",
        background=COLORS["paper"],
        foreground=COLORS["ink"],
        indicatorcolor=COLORS["paper"],
        padding=SPACING["xs"],
    )
    style.map(
        "TRadiobutton",
        background=[("active", COLORS["paper"])],
        indicatorcolor=[("selected", COLORS["accent"])],
    )
    style.configure(
        "TLabelframe",
        background=COLORS["paper"],
        bordercolor=COLORS["panel"],
        relief="solid",
    )
    style.configure(
        "TLabelframe.Label",
        background=COLORS["paper"],
        foreground=COLORS["forest"],
        font=font_spec(families, "text", FONT_SIZES["small"], "bold"),
    )
    style.configure(
        "Treeview",
        background=COLORS["paper"],
        fieldbackground=COLORS["paper"],
        foreground=COLORS["ink"],
        rowheight=32,
        borderwidth=0,
    )
    style.map(
        "Treeview",
        background=[("selected", COLORS["forest"])],
        foreground=[("selected", COLORS["paper"])],
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["panel"],
        foreground=COLORS["forest"],
        font=font_spec(families, "text", FONT_SIZES["small"], "bold"),
        relief="flat",
        padding=(SPACING["sm"], SPACING["xs"]),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", COLORS["panel"])],
    )
    style.configure(
        "TScrollbar",
        background=COLORS["panel"],
        troughcolor=COLORS["paper"],
        bordercolor=COLORS["paper"],
        arrowcolor=COLORS["forest"],
        width=12,
    )
    style.configure(
        "AppTitle.TLabel",
        font=font_spec(families, "display", FONT_SIZES["app_title"], "bold"),
    )
    style.configure(
        "AppBody.TLabel",
        font=font_spec(families, "text", FONT_SIZES["body"]),
    )
    style.configure(
        "AppNavigation.TButton",
        font=font_spec(families, "text", FONT_SIZES["small"], "bold"),
        foreground=COLORS["forest"],
        padding=(SPACING["sm"], SPACING["xs"]),
    )
    style.map(
        "AppNavigation.TButton",
        background=[("active", COLORS["forest"]), ("pressed", COLORS["accent"])],
        foreground=[("active", COLORS["paper"]), ("pressed", COLORS["paper"])],
    )
    style.configure(
        "AppEyebrow.TLabel",
        foreground=COLORS["accent"],
        font=font_spec(families, "mono", FONT_SIZES["tiny"], "bold"),
    )
    style.configure(
        "AppDivider.TFrame",
        background=COLORS["panel"],
    )
    style.configure(
        "LauncherAction.TButton",
        background=COLORS["forest"],
        foreground=COLORS["paper"],
        font=font_spec(families, "text", FONT_SIZES["tiny"], "bold"),
        padding=(SPACING["sm"], SPACING["xs"]),
    )
    style.map(
        "LauncherAction.TButton",
        background=[("active", COLORS["accent"]), ("pressed", COLORS["accent"])],
        foreground=[("active", COLORS["paper"]), ("pressed", COLORS["paper"])],
    )
    style.configure(
        "LauncherQuiet.TButton",
        background=COLORS["panel"],
        foreground=COLORS["forest"],
        font=font_spec(families, "text", FONT_SIZES["tiny"], "bold"),
        padding=(SPACING["sm"], SPACING["xs"]),
    )
    style.map(
        "LauncherQuiet.TButton",
        background=[("active", COLORS["forest"]), ("pressed", COLORS["accent"])],
        foreground=[("active", COLORS["paper"]), ("pressed", COLORS["paper"])],
    )
    style.configure(
        "CalendarNav.TButton",
        font=font_spec(families, "text", FONT_SIZES["small"], "bold"),
        padding=(SPACING["xs"], SPACING["xxs"]),
    )
    return families
