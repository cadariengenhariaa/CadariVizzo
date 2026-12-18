# Desenvolvimento

## Ambiente

- Python 3.14 (`py -3.14 --version`). O `scripts\_ambiente.bat` cria o `.venv` na raiz e instala `requirements-dev.txt` na primeira vez.
- Rodar a partir do código: `scripts\executar.bat` (ou, com o `.venv` ativo e `set PYTHONPATH=src`, `python -m cadari_vizzo`).

## Testes

- `scripts\testar.bat` roda o pytest em `tests\`. Parâmetros extras vão para o pytest: `scripts\testar.bat tests\test_utils.py -v`.
- `tests\conftest.py` coloca `src` no caminho de import e dá a cada teste uma pasta de dados temporária própria. Nenhum teste toca no drive Z:.
- `tests\interface\` tem os testes das telas: eles abrem janelas Tk de verdade. Rode com a sessão do Windows desbloqueada; se outra janela estiver segurando o foco, pode aparecer `grab failed`.
- `tests\test_config.py` garante que o núcleo não importa tkinter nem a interface.
- `tests\dados\` cobre o contrato de dados, o cadastro de obras, os ambientes e a migração, só com pastas temporárias.
- Toda correção de bug vem com um teste que falhava antes.

## Commits e versões

O histórico é modular: cada commit trata de um assunto só, e a versão sobe num commit próprio, no fim da atividade. Assim dá para ler, revisar e, se preciso, desfazer cada parte sem mexer no resto.

**Uma atividade do FlowUp = uma branch = um PR.** A branch nasce da `develop` (`CAV-NN/vizzo-x--titulo-da-atividade`) e volta para ela por PR com o título `[CAV-NN] Vizzo x Título da atividade`, que explica o que foi feito. Todos os commits da branch levam o número da atividade. O merge na `develop` é por merge commit, para os commits continuarem separados.

**Branches fixas:**

| Branch | O que tem | Quem entra |
|---|---|---|
| `develop` | Atividades prontas e revisadas, ainda não distribuídas | PRs das atividades |
| `main` | Exatamente a versão instalada na equipe (cada distribuição tem tag `vX.Y.Z`) | Só o PR `develop` → `main` da distribuição |

Correção urgente de produção: a branch nasce da `main`, o PR vai para a `main`, a versão é distribuída e, em seguida, a `main` é trazida para a `develop`.

**Formato do commit:** `[NN] tipo: título no infinitivo` (até 72 caracteres), uma linha em branco e o corpo com o que mudou e por quê.

**Um commit por assunto, nesta ordem quando houver mais de um:**

| Ordem | Tipo | O que entra | Muda a versão? |
|---|---|---|---|
| 1 | `refactor` | Reorganização de código sem mudar comportamento | Não, sozinho |
| 2 | `feat` | Funcionalidade nova, um commit por funcionalidade | Sim: MENOR (`1.2.0` → `1.3.0`) |
| 3 | `fix` | Correção, sempre com o teste que falhava antes | Sim: CORREÇÃO (`1.2.0` → `1.2.1`) |
| 4 | `test` | Testes sem mudar o código do programa | Não |
| 5 | `chore` | Comandos, build, dependências, configuração | Não, sozinho |
| 6 | `docs` | README, `docs/`, `design/` | Não |
| último | `chore` | `[NN] chore: atualizar versão para X.Y.Z` | É o commit da versão |

**Commit da versão** (o último da atividade, quando ela vai ser distribuída):

1. `__version__` em `src/cadari_vizzo/__init__.py`;
2. entrada nova no topo do `CHANGELOG.md`, com as seções Adicionado, Alterado, Corrigido e Removido, cada item com o `[NN]` da atividade;
3. a versão na linha de status do README.

**Qual número subir** (SemVer `MAIOR.MENOR.CORREÇÃO`, pelo commit mais forte da atividade):

- **MAIOR:** muda o uso ou quebra compatibilidade com quem já usa, por exemplo pasta de dados nova ou formato de arquivo incompatível (como a 2.0.0, que levou o banco para a base comum);
- **MENOR:** funcionalidade nova compatível (`feat`);
- **CORREÇÃO:** só correções (`fix`);
- só `refactor`, `test`, `chore` ou `docs`: não precisa subir; sobe junto com a próxima atividade que for distribuída.

A versão vale quando a `develop` vai para a `main`: tag `vX.Y.Z` e Release com o `.zip` (ver Distribuição).

## Executável e instalador

- `scripts\gerar_executavel.bat` usa `scripts\CadariVizzo.spec` (PyInstaller) e gera `dist\CadariVizzo\` e `dist\CadariVizzo-vX.Y.Z.zip`.
- Com o Inno Setup 6 instalado, também gera `dist\instalador\CadariVizzo_Setup.exe` a partir de `scripts\instalador.iss`, com a versão de `__version__`.
- O visual do instalador (tema escuro, painel lateral com a marca) usa as imagens de `assets\instalador\`. Se a marca mudar, gere de novo com `python scripts\gerar_imagens_instalador.py`.
- `scripts\gerar_executavel.bat diagnostico` usa `scripts\CadariVizzo_diagnostico.spec`: console aberto e banco temporário, para investigar erros do executável. Não distribuir.
- Arquivos de dados do projeto que o executável precisa (como `data\regras_clash.yaml`) têm que estar no `datas` dos dois `.spec`.

## Distribuição

1. Atualize `__version__` e o `CHANGELOG.md` (commit da versão, acima).
2. Gere o executável e teste no ambiente de Testes (`set CADARI_VIZZO_AMBIENTE=testes` antes de abrir o `.exe`).
3. Só na 2.1.0: rode `scripts\migrar_dados.bat` com a equipe fora do Vizzo (ver [base_de_dados.md](base_de_dados.md)).
4. PR da `develop` para a `main`, tag `vX.Y.Z` e Release com o `.zip`.
5. Copie o `CadariVizzo_Setup.exe` para `Z:\Biblioteca\Padronização\Cadari\Executaveis`.
6. Exija a versão nova: `scripts\exigir_versao.bat X.Y.Z`. Quem estiver com uma versão antiga não consegue mais abrir e vê onde está o instalador.
