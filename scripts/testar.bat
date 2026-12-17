@echo off
chcp 65001 >nul
rem Roda os testes automaticos de tests\ (pytest).
rem Os testes usam uma pasta de dados temporaria: nunca tocam no banco da rede.
setlocal
cd /d "%~dp0.."
call scripts\_ambiente.bat || exit /b 1
"%PY%" -m pytest -q %*
