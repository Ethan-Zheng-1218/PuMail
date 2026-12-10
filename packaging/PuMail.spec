# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
import ssl
import json
from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo, VarStruct, VSVersionInfo,
)

# Some build runtimes load a companion certificate policy from SSLContext.__new__.
# Keep that policy alongside the frozen ssl module; do not disable verification.
tls_policy = Path(ssl.__file__).with_name('codex-rejected-cas.pem')
tls_data = [(str(tls_policy), '.')] if tls_policy.is_file() else []


ROOT = Path(SPECPATH).resolve().parent
app_version = json.loads((ROOT / 'electron/package.json').read_text(encoding='utf-8'))['version']
windows_version = tuple(map(int, app_version.split('.'))) + (0,)
version_info = VSVersionInfo(
    ffi=FixedFileInfo(filevers=windows_version, prodvers=windows_version, fileType=0x1),
    kids=[
        StringFileInfo([StringTable('040904B0', [
            StringStruct('CompanyName', 'PuMail'),
            StringStruct('FileDescription', 'PuMail mail backend'),
            StringStruct('FileVersion', app_version),
            StringStruct('ProductName', 'PuMail'),
            StringStruct('ProductVersion', app_version),
            StringStruct('OriginalFilename', 'PuMail.exe'),
        ])]),
        VarFileInfo([VarStruct('Translation', [1033, 1200])]),
    ],
)

a = Analysis(
    [str(ROOT / 'backend' / 'server.py')],
    pathex=[str(ROOT / 'backend')],
    binaries=[],
    datas=[(str(ROOT / 'frontend'), 'frontend')] + tls_data,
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
    name='PuMail',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    version=version_info,
    icon=str(ROOT / 'packaging' / 'generated' / 'icon.ico'),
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
    name='PuMail',
)
