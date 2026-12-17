@echo off
chcp 65001 >nul
rem Migra o banco do Vizzo para a base comum, uma vez, com TODOS fora do Vizzo:
rem   Z:\Temporario\Joao Gabriel\Checklist de projetos issues  (versao de outubro)
rem   Z:\Desenvolvimento\Projetos\Vizzo\banco                  (versao [2] em diante)
rem     ->  Z:\Desenvolvimento\Dados\Vizzo
rem Une os dois bancos, guarda os originais, bloqueia as pastas antigas e grava a
rem versao minima. Se alguem estiver com o Vizzo aberto, nada e alterado.
rem Pede confirmacao antes de mexer em qualquer arquivo.
setlocal
cd /d "%~dp0.."
call scripts\_ambiente.bat || exit /b 1
"%PY%" -m cadari_vizzo.dados.migracao migrar %*
