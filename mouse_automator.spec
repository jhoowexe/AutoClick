# mouse_automator.spec
#
# Arquivo de configuração do PyInstaller.
# Gera um executável único (.exe) sem console, com todos os módulos embutidos.
#
# Como usar:
#   pyinstaller mouse_automator.spec
#
# O .exe gerado estará em:  dist/MouseAutomator.exe

import sys
from PyInstaller.building.build_main import Analysis, PYZ, EXE

block_cipher = None

a = Analysis(
    ['main.py'],                      # Ponto de entrada
    pathex=['.'],                     # Raiz do projeto
    binaries=[],
    datas=[],
    hiddenimports=[
        # pynput backends no Windows
        'pynput.mouse._win32',
        'pynput.keyboard._win32',
        # PySide6 módulos usados indiretamente
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclui módulos grandes que não usamos para reduzir tamanho
        'PySide6.QtWebEngineWidgets',
        'PySide6.QtMultimedia',
        'PySide6.QtNetwork',
        'PySide6.Qt3DCore',
        'matplotlib',
        'numpy',
        'PIL',
        'tkinter',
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
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MouseAutomator',            # Nome do .exe gerado
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,                         # Comprime com UPX se disponível
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,                    # Sem janela de console preta
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='assets/icon.ico',         # Descomente e coloque seu .ico para ícone
)
