@echo off
chcp 65001 >nul
rem Roda o Cadari Vizzo a partir do codigo.
rem Pelo codigo, o padrao e o ambiente de Testes (Z:\Desenvolvimento\Dados\Vizzo_Testes).
rem Producao: set CADARI_VIZZO_AMBIENTE=producao   Copia local: set CADARI_VIZZO_PASTA_DADOS=C:\copia
setlocal
cd /d "%~dp0.."
call scripts\_ambiente.bat || exit /b 1
"%PY%" -m cadari_vizzo %*
