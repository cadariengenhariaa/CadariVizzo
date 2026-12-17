@echo off
chcp 65001 >nul
rem Gera o executavel em dist\CadariVizzo\ (PyInstaller), o .zip da versao
rem para a Release e, se o Inno Setup estiver instalado, o instalador.
rem   scripts\gerar_executavel.bat               versao normal (distribuir)
rem   scripts\gerar_executavel.bat diagnostico   versao com console e banco temporario (nao distribuir)
setlocal
cd /d "%~dp0.."
call scripts\_ambiente.bat || exit /b 1

if not exist build mkdir build
"%PY%" -c "import cadari_vizzo; print(cadari_vizzo.__version__)" > build\versao.txt || exit /b 1
set /p VERSAO=<build\versao.txt

if /i "%~1"=="diagnostico" (
    echo Gerando Cadari Vizzo DIAGNOSTICO versao %VERSAO%...
    "%PY%" -m PyInstaller --noconfirm --clean --distpath dist --workpath build scripts\CadariVizzo_diagnostico.spec
    if errorlevel 1 goto falhou
    echo Pronto: dist\CadariVizzoDebug\  ^(nao distribuir^)
    exit /b 0
)

echo Gerando Cadari Vizzo versao %VERSAO%...
"%PY%" -m PyInstaller --noconfirm --clean --distpath dist --workpath build scripts\CadariVizzo.spec
if errorlevel 1 goto falhou

powershell -NoProfile -Command "Compress-Archive -Path 'dist\CadariVizzo' -DestinationPath 'dist\CadariVizzo-v%VERSAO%.zip' -Force"
if errorlevel 1 exit /b 1

rem Inno Setup instalado para todos (Program Files) ou so para o usuario (winget --scope user).
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if exist "%ISCC%" (
    "%ISCC%" /Q /DMyAppVersion=%VERSAO% scripts\instalador.iss
    if errorlevel 1 goto falhou
) else (
    echo Inno Setup nao encontrado: o instalador nao foi gerado.
)

echo.
echo Pronto:
echo   dist\CadariVizzo\                         (pasta do programa)
echo   dist\CadariVizzo-v%VERSAO%.zip            (anexar na Release do GitHub)
if exist "dist\instalador\CadariVizzo_Setup.exe" echo   dist\instalador\CadariVizzo_Setup.exe    (copiar para a rede)
exit /b 0

:falhou
echo A geracao do executavel falhou. Veja as mensagens acima.
exit /b 1
