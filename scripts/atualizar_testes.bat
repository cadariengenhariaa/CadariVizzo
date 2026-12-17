@echo off
chcp 65001 >nul
rem Copia o banco de Producao para o ambiente de Testes:
rem   Z:\Desenvolvimento\Dados\Vizzo  ->  Z:\Desenvolvimento\Dados\Vizzo_Testes
rem Nunca no sentido contrario. Pede confirmacao antes de copiar.
setlocal
cd /d "%~dp0.."
call scripts\_ambiente.bat || exit /b 1
"%PY%" -m cadari_vizzo.dados.migracao atualizar-testes %*
