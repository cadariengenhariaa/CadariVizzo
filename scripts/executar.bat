@echo off
chcp 65001 >nul
rem Roda o Cadari Vizzo a partir do codigo.
rem Para usar uma copia do banco: set CADARI_VIZZO_PASTA_DADOS=C:\caminho\da\copia
setlocal
cd /d "%~dp0.."
call scripts\_ambiente.bat || exit /b 1
"%PY%" -m cadari_vizzo %*
