<p align="center">
  <img src="assets/logo_cadari_vizzo.png" alt="Marca do Cadari Vizzo" width="260">
</p>

# Cadari Vizzo

Verificação, certificação e acompanhamento de projetos da Cadari: pranchas em PDF e modelos BIM em IFC, num só lugar.

**Status:** em produção · **Versão:** 2.1.0 · **Python:** 3.14 · [Histórico de versões](CHANGELOG.md)

## Índice

- [Sobre o projeto](#sobre-o-projeto)
- [Funcionalidades](#funcionalidades)
- [Como usar](#como-usar)
- [Conceitos rápidos](#conceitos-rápidos)
- [Tecnologias](#tecnologias)
- [Instalação para desenvolvimento](#instalação-para-desenvolvimento)
- [Comandos](#comandos)
- [Gerar o executável](#gerar-o-executável)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Onde fica cada coisa](#onde-fica-cada-coisa)
- [Como contribuir](#como-contribuir)
- [Documentação](#documentação)
- [Pessoas desenvolvedoras](#pessoas-desenvolvedoras)
- [Licença](#licença)

## Sobre o projeto

Na verificação de um projeto, quem verifica aponta problemas nas pranchas e nos modelos, o projetista responde e o coordenador acompanha até tudo estar resolvido. Antes do Vizzo isso ficava espalhado em PDFs anotados, planilhas e e-mails. O Cadari Vizzo junta tudo: cada problema (issue) fica marcado no lugar exato da prancha ou do elemento do modelo, com responsável, status e histórico, gravado num banco compartilhado na rede.

Quem usa: projetistas, coordenação de projetos e Setor BIM.

| Entra | Sai |
|---|---|
| Pranchas em PDF e modelos IFC da pasta da obra | Issues com status e histórico, pranchas certificadas com selo, PDF anotado |
| Cadastro de obras (`RELAÇÃO DE PROJETOS.xlsm`) | Relatórios de interferências (PDF, XLSX, BCF e JSON) |
| Modelos IFC de várias disciplinas | Dashboard de pendências por obra, disciplina e pessoa |

## Funcionalidades

- **Validação de pranchas (PDF):** marcar problemas na prancha, responder, mudar status, atribuir responsável, desenhar, medir e baixar o PDF anotado.
- **Certificação:** carimbar a prancha com selo de aprovação (APR, APCA, APCR, RPV).
- **Visualizador IFC:** abrir o modelo 3D, filtrar por tipo e marcar problemas em elementos.
- **Clash Detection:** encontrar interferências entre disciplinas e exportar relatório. Detalhes em [docs/clash_detection.md](docs/clash_detection.md).
- **Verificações (VRF):** listar os documentos da pasta VRF da obra e abrir direto na verificação.
- **Início, Painel de controle e Dashboard:** pendências de cada pessoa e da equipe.
- **Contas e perfis:** login, projetista, coordenador e administrador, gerenciamento de usuários.
- **Tema:** modo dia, noite e dois modos para daltonismo.
- **Versão sempre à vista:** no título, na barra lateral e no login; versão desatualizada não abre e mostra onde está o instalador.

## Como usar

Esta seção é para quem só usa o programa. Não precisa instalar Python nem Git. O passo a passo completo, com imagens, está no **Manual de utilização - Cadari Vizzo.pdf**, na pasta `Z:\Biblioteca\Padronização\Cadari\Cadari Vizzo`.

1. Instale com o `CadariVizzo_Setup.exe` da mesma pasta (não precisa de administrador).
2. Abra **Cadari Vizzo** pelo atalho da área de trabalho e entre com seu usuário e senha.
3. Escolha a obra e a disciplina da sessão.
4. Em **Meus projetos** ou **Verificações**, abra a prancha ou o modelo e marque os problemas.

Se aparecer um erro, abra um chamado em **Ajuda e suporte** (barra lateral) com o print da tela e o arquivo de log da pasta `logs`, ao lado do executável.

## Conceitos rápidos

Termos que aparecem daqui para baixo, para quem não programa no dia a dia.

| Termo | O que significa aqui |
|---|---|
| Issue | Um problema apontado numa prancha ou num modelo, com status, responsável e histórico. |
| Pasta de dados | A pasta da rede com o banco do Vizzo: `Z:\Desenvolvimento\Dados\Vizzo` (ver [docs/base_de_dados.md](docs/base_de_dados.md)). |
| Ambiente | Produção (dados reais, usado pelo executável) ou Testes (cópia, usado por quem roda o código). |
| Repositório | A pasta do projeto no GitHub, com todo o histórico de alterações. |
| Commit | Um registro de alteração no repositório, com uma mensagem dizendo o que mudou. |
| Branch | Uma cópia de trabalho do código, separada da versão oficial, onde uma tarefa é feita. |
| Pull Request (PR) | O pedido para juntar uma branch ao código oficial, com revisão de outra pessoa. |
| Atividade do FlowUp | O número da tarefa no FlowUp, entre colchetes (ex.: `[12]`). Vai na branch, no commit e no PR. |
| Terminal | A janela de comandos do Windows (Prompt de Comando ou PowerShell). |
| Ambiente virtual (`.venv`) | Uma pasta com o Python e as bibliotecas só deste projeto, para não misturar com outros. |
| Executável (`.exe`) | O programa pronto, que a equipe abre com dois cliques. |

## Tecnologias

| Tecnologia | Para que é usada |
|---|---|
| Python 3.14 | Linguagem do programa |
| tkinter | Telas |
| PyMuPDF | Leitura e anotação de PDF |
| ifcopenshell e VTK | Leitura e visualização 3D de IFC |
| trimesh, python-fcl, rtree, manifold3d | Geometria e detecção de interferências |
| reportlab, openpyxl, matplotlib | Relatórios PDF/XLSX e gráficos do Dashboard |
| pytest | Testes automáticos |
| PyInstaller e Inno Setup | Geração do executável e do instalador |

## Instalação para desenvolvimento

Esta seção é para quem vai alterar o código.

**Pré-requisitos**

| Item | Como conferir |
|---|---|
| Windows 10 ou 11 | |
| Python 3.14, instalado com a opção "Add python.exe to PATH" | no terminal: `py -3.14 --version` |
| Git ou GitHub Desktop | no terminal: `git --version` |
| Acesso ao drive Z: | abrir `Z:\Desenvolvimento\Dados` no Explorer |
| Inno Setup 6 (só para gerar o instalador) | existe `C:\Program Files (x86)\Inno Setup 6\ISCC.exe` |

**Passo a passo**

1. Baixe o repositório. No terminal, dentro da pasta onde você guarda projetos:

   ```bat
   git clone https://github.com/cadariengenhariaa/CadariVizzo.git
   cd CadariVizzo
   ```

2. Rode os testes. Na primeira vez, o comando cria o ambiente virtual e instala as bibliotecas (leva alguns minutos):

   ```bat
   scripts\testar.bat
   ```

   No final deve aparecer `passed`, sem `failed`. Os testes usam uma pasta temporária: nunca tocam no banco da rede.

3. Abra o programa a partir do código:

   ```bat
   scripts\executar.bat
   ```

   Pelo código, o Vizzo abre no ambiente de **Testes** (`Z:\Desenvolvimento\Dados\Vizzo_Testes`, título com `[TESTES]`), nunca nos dados reais. Se a pasta de Testes ainda não existir, crie com `scripts\atualizar_testes.bat`.

Para usar uma cópia local em vez da rede, antes do passo 3:

```bat
set CADARI_VIZZO_PASTA_DADOS=C:\temp\vizzo_teste
```

Com a pasta vazia (com `entrada\` e `saida\` dentro), o Vizzo cria a conta de administrador inicial e mostra a senha temporária uma única vez.

## Comandos

Todos rodam no terminal, a partir da pasta do repositório. Quem tem o `make` instalado pode usar a segunda coluna; o resultado é o mesmo.

| Windows | Com make | O que faz |
|---|---|---|
| `scripts\executar.bat` | `make executar` | Abre o programa a partir do código |
| `scripts\testar.bat` | `make testar` | Roda os testes automáticos |
| `scripts\cobertura.bat` | `make cobertura` | Roda os testes e mostra quanto do código eles cobrem (`docs\gerado\cobertura\index.html`) |
| `scripts\gerar_executavel.bat` | `make executavel` | Gera o executável, o `.zip` da versão e o instalador em `dist\` |
| `scripts\gerar_executavel.bat diagnostico` | | Gera a versão de diagnóstico (com console e banco temporário; não distribuir) |
| `scripts\limpar.bat` | `make limpar` | Apaga as pastas geradas (`build\`, `dist\`, `docs\gerado\`) |
| `scripts\atualizar_testes.bat` | | Copia o banco de Produção para Testes (pede confirmação) |
| `scripts\migrar_dados.bat` | | Une os dois bancos antigos na base comum, uma vez, na distribuição da 2.1.0 (pede confirmação) |
| `scripts\exigir_versao.bat` | | Exige a versão mínima: versões antigas do Vizzo param de abrir (pede confirmação) |

## Gerar o executável

1. Confira se a versão em `src\cadari_vizzo\__init__.py` e a primeira entrada do `CHANGELOG.md` são a mesma.
2. Rode `scripts\gerar_executavel.bat`.
3. Saem em `dist\`:
   - `CadariVizzo\`: a pasta do programa;
   - `CadariVizzo-vX.Y.Z.zip`: o pacote para a Release do GitHub;
   - `instalador\CadariVizzo_Setup.exe`: o instalador (só se o Inno Setup estiver instalado).
4. Teste o executável com uma cópia dos dados (`set CADARI_VIZZO_PASTA_DADOS=...` antes de abrir).
5. Anexe o `.zip` na Release do GitHub e copie o instalador para `Z:\Biblioteca\Padronização\Cadari\Executaveis`.
6. Rode `scripts\exigir_versao.bat X.Y.Z` para as versões antigas pararem de abrir.

## Estrutura do repositório

```
CadariVizzo/
├── src/
│   └── cadari_vizzo/            # código do programa
│       ├── __init__.py           # versão (__version__)
│       ├── __main__.py           # ponto de entrada
│       ├── diagnostico.py        # ponto de entrada da versão de diagnóstico
│       ├── config.py             # pastas, config.json, log e constantes
│       ├── utils.py              # issues: carregar, salvar, mesclar, filtrar
│       ├── certificacao.py       # selos de aprovação das pranchas
│       ├── projeto_vrf.py        # pastas de obra e VRF na rede
│       ├── bcf_import.py         # importação de issues de arquivos BCF
│       ├── pdf_exportacao.py     # cópia da prancha com as anotações
│       ├── preferencias.py       # preferências locais (tema, último usuário)
│       ├── instancia_unica.py    # uma janela do app por usuário
│       ├── dados/                # contrato de dados, banco JSON, cadastro de obras, migração
│       ├── auth/                 # contas, senhas, papéis e sessão salva
│       ├── clash/                # motor de detecção de interferências e relatórios
│       ├── dashboard/            # agregações para o Dashboard e o Painel
│       └── interface/            # telas (tkinter): app, visualizadores, diálogos, tema
├── tests/                        # testes automáticos (pytest)
│   └── interface/                # testes das telas
├── design/                       # decisões de design e análise das tarefas
├── data/                         # dados versionados que o programa lê
│   ├── regras_clash.yaml         # regras do Clash Detection
│   └── modelos/                  # modelos que ficam só na rede (ver README da pasta)
├── assets/                       # marca, ícones e imagens das telas (instalador/: imagens do instalador)
├── scripts/                      # comandos (.bat), .spec do PyInstaller e instalador
├── docs/                         # documentação (gerado/ fica fora do Git)
│   └── imagens/                  # prints usados na documentação
├── .github/                      # modelo de descrição de Pull Request
├── .gitignore                    # o que o Git nunca deve enviar
├── .gitattributes                # fim de linha e arquivos binários
├── Makefile                      # os mesmos comandos de scripts/, para quem usa make
├── config.example.json           # modelo do config.json da pasta de dados
├── requirements.txt              # bibliotecas do programa
├── requirements-dev.txt          # bibliotecas de desenvolvimento
├── CHANGELOG.md                  # histórico de versões
└── README.md                     # este arquivo
```

## Onde fica cada coisa

| O quê | Onde | Vai para o GitHub? |
|---|---|---|
| Código, imagens, testes e documentação | este repositório | Sim |
| Banco (issues, usuários, clashes, anotações) e backups | `Z:\Desenvolvimento\Dados\Vizzo\saida` (Testes: `Vizzo_Testes`) | **Não, nunca** |
| `config.json` real | `Z:\Desenvolvimento\Dados\Vizzo\entrada\config.json` | **Não, nunca** (o repositório leva o `config.example.json`) |
| Instalador (`CadariVizzo_Setup.exe`) | `Z:\Biblioteca\Padronização\Cadari\Executaveis` | Não |
| Manual, configuração do exportador IFC e identidade visual | `Z:\Biblioteca\Padronização\Cadari\Cadari Vizzo` | Não |
| Preferências e sessão salva de cada pessoa | `%APPDATA%\CadariVizzo` | Não |
| Logs | pasta `logs` ao lado do executável | Não |
| Executável usado pela equipe | gerado em `dist\` | Não (vai anexado na Release) |

## Como contribuir

Toda alteração segue o Processo de desenvolvimento do TI Cadari:

1. Pegue a atividade no FlowUp (ex.: `[12]`).
2. Crie a branch a partir da `develop` (nunca da `main`): `CAV-12/vizzo-x--criar-tela-de-login`.
3. Faça os commits no padrão: `[12] feat: criar tela de login`. Uma atividade = uma branch = um PR.
4. Abra o PR **para a `develop`** com o título `[CAV-12] Vizzo x Criar tela de login`, explique o que foi feito pelo modelo de `.github/` e peça revisão.
5. Depois da aprovação, faça o merge na `develop` (merge commit, para manter os commits separados).
6. A `develop` só vai para a `main` quando a versão for distribuída, por um PR `develop` → `main` (ver `docs/desenvolvimento.md`, Distribuição). A `main` é sempre o que está instalado na equipe.

| Tipo | Quando usar | Exemplo |
|---|---|---|
| `feat` | Nova funcionalidade | `[12] feat: criar tela de login` |
| `fix` | Correção de erro | `[31] fix: corrigir filtro de issues por obra` |
| `docs` | Documentação | `[45] docs: atualizar README com instalação` |
| `refactor` | Melhoria sem mudar comportamento | `[40] refactor: dividir o visualizador de PDF` |
| `test` | Testes automáticos | `[41] test: adicionar testes da certificação` |
| `style` | Formatação, sem mudar lógica | `[60] style: padronizar indentação da interface` |
| `chore` | Configuração e dependências | `[52] chore: atualizar versão do PyMuPDF` |

O título do commit usa verbo no infinitivo e completa a frase "Este commit vai...".

## Documentação

| Documento | Conteúdo |
|---|---|
| [docs/arquitetura.md](docs/arquitetura.md) | Módulos, fluxo principal e regras do banco |
| [docs/base_de_dados.md](docs/base_de_dados.md) | Base de dados comum: pastas, ambientes, contrato de dados e migração |
| [docs/configuracao.md](docs/configuracao.md) | Ambientes, `config.json` e variáveis de ambiente |
| [docs/desenvolvimento.md](docs/desenvolvimento.md) | Ambiente, testes, commits e versões, geração do executável e distribuição |
| [docs/clash_detection.md](docs/clash_detection.md) | Como funciona e como configurar o Clash Detection |
| [design/](design/) | Decisões de design |
| [CHANGELOG.md](CHANGELOG.md) | O que mudou em cada versão |

## Pessoas desenvolvedoras

| Nome | Função |
|---|---|
| Setor BIM, Cadari Engenharia | Desenvolvimento e manutenção |

## Licença

Uso interno da Cadari Engenharia. Todos os direitos reservados.
