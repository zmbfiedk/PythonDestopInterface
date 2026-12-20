# -*- mode: python ; coding: utf-8 -*-


datas = [
    ("Assets/Fonts/Fraunces.ttf", "Assets/Fonts"),
    ("Assets/Fonts/Fraunces-OFL.txt", "Assets/Fonts"),
    ("Assets/Fonts/DM-Sans.ttf", "Assets/Fonts"),
    ("Assets/Fonts/DM-Sans-OFL.txt", "Assets/Fonts"),
]

a = Analysis(
    ["Main.py"],
    pathex=[SPECPATH],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PythonDesktopInterface",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="PythonDesktopInterface",
)
