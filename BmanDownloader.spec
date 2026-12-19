# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all, collect_submodules

# unrar2-cffi ships unrar.dll inside the package; collect_all brings it along.
unrar_datas, unrar_binaries, unrar_hidden = collect_all('unrar.cffi')


a = Analysis(
    ['BmanDownloader.py'],
    pathex=[],
    binaries=unrar_binaries,
    datas=unrar_datas + [('retro/sources.json', 'retro')],
    hiddenimports=['tkinter', 'tkinter.filedialog', 'tkinter.messagebox', 'curl_cffi', 'bman_archive', 'bman_switch', 'bman_settings', 'retro', 'retro.bman_core', 'retro.bman_ui', 'fatx360', 'bman_core', 'bman_ui', 'xgd_to_god', 'xgd_extract', 'xefu_compat_data'] + collect_submodules('py7zr') + unrar_hidden,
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
    a.binaries,
    a.datas,
    [],
    name='BmanDownloader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    uac_admin=True,
    icon=['Bman_Logo.ico'],
)
