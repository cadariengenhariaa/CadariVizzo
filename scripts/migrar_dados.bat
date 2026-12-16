@echo off
chcp 65001 >nul
rem Migra o banco do Vizzo para a base comum (uma vez, ao distribuir a 2.0.0):
rem   Z:\Desenvolvimento\Projetos\Vizzo\banco  ->  Z:\Desenvolvimento\Dados\Vizzo
rem Copia o banco e desativa a pasta antiga (arquivos viram .migrado).
rem Pede confirmacao antes de mexer em qualquer arquivo.
setlocal
cd /d "%~dp0.."
call scripts\_ambiente.bat || exit /b 1
"%PY%" -m cadari_vizzo.dados.migracao migrar %*
