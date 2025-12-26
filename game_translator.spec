# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Дополнительные данные для включения в сборку
added_files = [
    ('config.py', '.'),
]

# Скрытые импорты (библиотеки, которые PyInstaller может не найти автоматически)
hidden_imports = [
    # Core modules
    'paddleocr',
    'paddlepaddle',
    'paddle',
    'paddle.device',
    'deep_translator',
    'langdetect',
    'keyboard',
    'mss',
    'PIL',
    'cv2',
    'numpy',
    'PyQt5',

    # XML modules (needed by pkg_resources)
    'xml',
    'xml.etree',
    'xml.etree.ElementTree',

    # Standard library modules sometimes missed
    'pkg_resources',
    'pkg_resources.py2_warn',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=added_files,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',  # Исключаем ненужные тяжелые библиотеки
        'tkinter',
        'unittest',
        'pydoc',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='GameTranslator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # True = показывает консоль для отладки, False = скрывает
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Можно добавить иконку: icon='icon.ico'
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='GameTranslator',
)
