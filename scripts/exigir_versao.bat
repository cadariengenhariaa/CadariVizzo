@echo off
chcp 65001 >nul
rem Exige uma versao minima do Vizzo na Producao (entrada\config.json):
rem versoes mais antigas param de abrir e mostram onde esta o instalador.
rem   scripts\exigir_versao.bat            usa a versao deste codigo
rem   scripts\exigir_versao.bat 2.1.0      usa a versao informada
rem Rode DEPOIS de copiar o instalador novo para a rede.
setlocal
cd /d "%~dp0.."
call scripts\_ambiente.bat || exit /b 1
"%PY%" -m cadari_vizzo.dados.migracao exigir-versao %*
