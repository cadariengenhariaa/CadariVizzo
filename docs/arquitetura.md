# Arquitetura

## Visão geral

O Cadari Vizzo é um app desktop em Python com telas em tkinter. Não há servidor: cada computador lê e grava arquivos JSON numa pasta compartilhada da rede (a pasta de dados). O código tem duas camadas:

| Camada | Onde | Pode importar tkinter? |
|---|---|---|
| Núcleo: regras, banco, cálculos, clash, relatórios | `src/cadari_vizzo/` (fora de `interface/`) | Não |
| Interface: janelas, telas, diálogos, tema | `src/cadari_vizzo/interface/` | Sim |

A interface chama o núcleo; o núcleo nunca chama a interface. Quando o núcleo precisa avisar o usuário (ex.: rede fora), ele chama a função registrada pela interface em `utils.definir_avisos()` e também grava no log.

## Módulos do núcleo

| Módulo | Responsabilidade |
|---|---|
| `config.py` | Ambientes, pasta de dados, `config.json`, `recurso()`/`dado()`, log, listas de status/tipos/disciplinas/setores, selos |
| `dados/contrato.py` | Contrato de dados: arquivos, subpastas, formato e limites (comentário até 500 caracteres) |
| `dados/banco_json.py` | Leitura e gravação do banco: recusa gravar com a rede fora, backup antes de gravar, gravação atômica |
| `dados/obras.py` | Leitura do cadastro de obras (RELAÇÃO DE PROJETOS) |
| `dados/migracao.py` | Migração do banco antigo e atualização de Testes a partir de Produção |
| `utils.py` | Issues: carregar, salvar com mesclagem entre computadores, registrar comentário, transferir atribuições, filtros |
| `certificacao.py` | Estado do selo de cada prancha a partir das anotações |
| `projeto_vrf.py` | Pastas de obra (`Z:\Projetos\Ativos\<CA>`) e documentos da VRF |
| `bcf_import.py` | Importação de issues de arquivos BCF |
| `pdf_exportacao.py` | Gera a cópia da prancha com as anotações (botão "Baixar") |
| `preferencias.py` | Preferências locais em `%APPDATA%\CadariVizzo` |
| `instancia_unica.py` | Mutex do Windows: uma janela do app por usuário |
| `auth/usuarios.py` | Contas, senhas (hash com sal), papéis, bootstrap do administrador |
| `auth/sessao.py` | Login salvo ("continuar conectado") com token |
| `dashboard/` | Agregações puras para Início, Painel de controle e Dashboard |
| `clash/` | Motor de interferências: pré-checagens, índice espacial, fase fina, exclusões, rastreamento, relatórios. Ver `clash_detection.md` |

## Telas (interface)

| Módulo | Tela |
|---|---|
| `app.py` | Janela principal (`AppCDE`): login, sessão, navegação entre telas, cache de telas |
| `shell.py` | Barra lateral e barra superior |
| `tela_inicio.py`, `painel_controle.py`, `tela_dashboard.py` | Início, Painel de controle (equipe, conformidade) e Dashboard |
| `tela_projetos.py`, `tela_verificacao.py` | Meus projetos (PDF/IFC) e Verificações (VRF) |
| `pdf_viewer.py`, `painel_comentarios.py` | Visualizador de PDF e painel de comentários/descrição |
| `ifc_viewer.py`, `painel_issue.py`, `tela_clash.py` | Visualizador IFC, issues do IFC e aba de Clash Detection |
| `tela_consulta.py` | Consulta e gestão de todas as issues |
| `dialogos.py`, `dialogos_conta.py`, `painel_usuarios.py`, `modal.py` | Diálogos de issue, login/conta, gestão de usuários e base dos modais |
| `componentes.py`, `atalhos.py`, `corretor.py`, `tema.py`, `visual_login.py` | Componentes visuais, atalhos, corretor ortográfico, paletas e tela de login |

## Banco na rede

Arquivos em `config.DB_DIR`, a pasta `saida\` da pasta de dados (Produção: `Z:\Desenvolvimento\Dados\Vizzo\saida`). Estrutura completa, ambientes e contrato em [base_de_dados.md](base_de_dados.md):

| Arquivo | Conteúdo |
|---|---|
| `db_issues.json` | Issues de PDF e IFC |
| `db_usuarios.json` | Contas, hashes de senha e sessões |
| `db_clashes.json` | Resultados do Clash Detection por revisão |
| `db_anotacoes_pdf.json` | Desenhos, selos e marcações livres das pranchas |
| `backups/` | Cópias automáticas antes de cada gravação (no máximo uma a cada 10 minutos por arquivo, até 50) |

Como vários computadores gravam no mesmo arquivo, `utils.salvar_banco_dados` mescla o que está na memória com o que está no disco antes de gravar (`mesclar_issues`).

## Fluxo principal

1. `__main__.main()` configura o log (com versão e ambiente), garante instância única e abre `AppCDE`.
2. `AppCDE` mostra o login (ou entra direto com a sessão salva), carrega issues e cadastro de obras.
3. O usuário escolhe obra/disciplina e navega pelas telas; cada ação grava no banco pela camada do núcleo.
