@echo off
REM ============================================================
REM  build.bat — Gera MouseAutomator.exe com PyInstaller
REM  Execute este arquivo dentro da pasta mouse_automator/
REM ============================================================

echo.
echo  ======================================
echo   Mouse Automator — Build para Windows
echo  ======================================
echo.

REM Verifica se o Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado. Instale em python.org e tente novamente.
    pause
    exit /b 1
)

REM Ativa o ambiente virtual se existir
if exist ".venv\Scripts\activate.bat" (
    echo [INFO] Ativando ambiente virtual...
    call .venv\Scripts\activate.bat
) else (
    echo [AVISO] Ambiente virtual nao encontrado. Usando Python global.
)

REM Instala/atualiza dependências
echo.
echo [1/3] Instalando dependencias...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias.
    pause
    exit /b 1
)

REM Instala PyInstaller
echo [2/3] Instalando PyInstaller...
pip install pyinstaller --quiet
if errorlevel 1 (
    echo [ERRO] Falha ao instalar PyInstaller.
    pause
    exit /b 1
)

REM Limpa builds anteriores
echo [3/3] Limpando builds anteriores...
if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build

REM Executa o build
echo.
echo [BUILD] Gerando executavel... (pode levar 1-3 minutos)
echo.
pyinstaller mouse_automator.spec

REM Verifica resultado
if exist "dist\MouseAutomator.exe" (
    echo.
    echo  ============================================
    echo   BUILD CONCLUIDO COM SUCESSO!
    echo   Executavel: dist\MouseAutomator.exe
    echo  ============================================
    echo.
    echo  Voce pode copiar MouseAutomator.exe para
    echo  qualquer pasta e executar diretamente.
    echo.
    explorer dist
) else (
    echo.
    echo [ERRO] Build falhou. Verifique as mensagens acima.
    echo.
)

pause
