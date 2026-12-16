# Desenvolvimento

## Ambiente

- Python 3.14 (`py -3.14 --version`). O `scripts\_ambiente.bat` cria o `.venv` na raiz e instala `requirements-dev.txt` na primeira vez.
- Rodar a partir do código: `scripts\executar.bat` (ou, com o `.venv` ativo e `set PYTHONPATH=src`, `python -m cadari_vizzo`).

## Testes

- `scripts\testar.bat` roda o pytest em `tests\`. Parâmetros extras vão para o pytest: `scripts\testar.bat tests\test_utils.py -v`.
- `tests\conftest.py` coloca `src` no caminho de import e dá a cada teste uma pasta de dados temporária própria. Nenhum teste toca no drive Z:.
- `tests\interface\` tem os testes das telas: eles abrem janelas Tk de verdade. Rode com a sessão do Windows desbloqueada; se outra janela estiver segurando o foco, pode aparecer `grab failed`.
- `tests\test_config.py` garante que o núcleo não importa tkinter nem a interface.
- Toda correção de bug vem com um teste que falhava antes.

## Executável e instalador

- `scripts\gerar_executavel.bat` usa `scripts\CadariVizzo.spec` (PyInstaller) e gera `dist\CadariVizzo\` e `dist\CadariVizzo-vX.Y.Z.zip`.
- Com o Inno Setup 6 instalado, também gera `dist\instalador\CadariVizzo_Setup.exe` a partir de `scripts\instalador.iss`, com a versão de `__version__`.
- `scripts\gerar_executavel.bat diagnostico` usa `scripts\CadariVizzo_diagnostico.spec`: console aberto e banco temporário, para investigar erros do executável. Não distribuir.
- Arquivos de dados do projeto que o executável precisa (como `data\regras_clash.yaml`) têm que estar no `datas` dos dois `.spec`.

## Distribuição

1. Atualize `__version__` e o `CHANGELOG.md`.
2. Gere o executável e teste com uma cópia dos dados.
3. PR da `develop` para a `main`, tag `vX.Y.Z` e Release com o `.zip`.
4. Copie o `CadariVizzo_Setup.exe` para `Z:\Biblioteca\Padronização\Cadari\Cadari Vizzo`.
