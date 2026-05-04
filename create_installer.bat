@echo off
REM ============================================================
REM  create_installer.bat
REM
REM  Compila o instalador Mouse Automator usando Inno Setup.
REM  Pré-requisito: ter rodado build.bat antes (gera o .exe).
REM
REM  O instalador final ficará em:
REM    installer_output\MouseAutomator_Setup.exe
REM ============================================================

echo.
echo  ================================================
echo   Mouse Automator — Criando Instalador Windows
echo  ================================================
echo.

REM ── Verifica se o .exe do app existe ────────────────────────
if not exist "dist\MouseAutomator.exe" (
    echo [ERRO] dist\MouseAutomator.exe nao encontrado!
    echo.
    echo  Execute build.bat primeiro para gerar o executavel.
    echo.
    pause
    exit /b 1
)
echo [OK] Executavel encontrado: dist\MouseAutomator.exe

REM ── Procura o Inno Setup em locais comuns ───────────────────
set ISCC=""

if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set ISCC="C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    goto :found
)
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set ISCC="C:\Program Files\Inno Setup 6\ISCC.exe"
    goto :found
)
if exist "C:\Program Files (x86)\Inno Setup 5\ISCC.exe" (
    set ISCC="C:\Program Files (x86)\Inno Setup 5\ISCC.exe"
    goto :found
)

REM Tenta via PATH
where ISCC >nul 2>&1
if not errorlevel 1 (
    set ISCC=ISCC
    goto :found
)

echo [ERRO] Inno Setup nao encontrado!
echo.
echo  Instale o Inno Setup 6 gratuitamente em:
echo  https://jrsoftware.org/isdl.php
echo.
pause
exit /b 1

:found
echo [OK] Inno Setup encontrado: %ISCC%

REM ── Cria pasta de saída ─────────────────────────────────────
if not exist "installer_output" mkdir installer_output

REM ── Compila o instalador ────────────────────────────────────
echo.
echo [BUILD] Compilando instalador...
echo.
%ISCC% "installer.iss"

REM ── Verifica resultado ──────────────────────────────────────
if exist "installer_output\MouseAutomator_Setup.exe" (
    echo.
    echo  ================================================
    echo   INSTALADOR CRIADO COM SUCESSO!
    echo.
    echo   installer_output\MouseAutomator_Setup.exe
    echo  ================================================
    echo.
    echo  Distribua esse arquivo para qualquer pessoa.
    echo  Ela so precisa dar dois cliques para instalar.
    echo.
    explorer installer_output
) else (
    echo.
    echo [ERRO] Falha ao criar o instalador.
    echo  Verifique as mensagens acima para detalhes.
    echo.
)

pause
