# -*- mode: python ; coding: utf-8 -*-

import os

block_cipher = None

dist_root = os.path.join(SPECPATH, "agrogeo-v2", "frontend", "dist")

a = Analysis(
    ['server.py'],
    pathex=[],
    binaries=[],
    datas=[
        (dist_root, os.path.join("agrogeo-v2", "frontend", "dist")),
    ],
    hiddenimports=['mimetypes'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter', 'PyQt5', 'PyQt6', 'PySide2', 'PySide6',
        'matplotlib', 'scipy', 'pandas', 'numpy',
        'PIL', 'Pillow', 'Crypto', 'cryptography',
        'setuptools', 'wheel', 'pip',
    ],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AgroGeo',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
