# Histórico de versões

Formato: a versão mais nova primeiro. Cada versão distribuída tem uma entrada aqui, o mesmo número em `__version__` (`src/cadari_vizzo/__init__.py`) e uma tag `vX.Y.Z` no Git.

Seções usadas em cada versão, só as que tiverem conteúdo: Adicionado, Alterado, Corrigido, Removido.

## 2.2.0 (2026-12-18)

Atividades [7] Abertura automática das abas e [16] Ajustar versionamento do programa.

### Adicionado
- [16] Instalador com a identidade visual da Cadari: tema escuro no azul petróleo do Vizzo, tela de boas-vindas com a fachada e as marcas, e ícone do Vizzo no topo das telas.

### Alterado
- [7] Escolher a ferramenta Comentar (botão ou tecla C) já abre a seção Problemas do painel do PDF, mesmo vindo de Comentários, da Certificação ou com o painel escondido.
- [16] O instalador fica em `Z:\Biblioteca\Padronização\Cadari\Executaveis`, e o aviso de versão desatualizada aponta para lá.

### Corrigido
- [7] Tela cheia (F11) fica no monitor em que a janela está, sem piscar nem recriar a janela.

## 2.1.1 (2026-12-17)

Correção da atividade [15] Base de Dados x programas internos.

### Corrigido
- [15] "Falha ao salvar no banco de dados da rede... [WinError 5] Acesso negado" quando outro Vizzo estava lendo o banco no mesmo instante. A gravação agora espera o arquivo ser liberado (até ~15 s), cada gravação usa um temporário próprio e a leitura não segura o arquivo aberto.

## 2.1.0 (2026-12-17)

Atividade [16] Ajustar versionamento do programa, e migração da [15] completada depois da comparação dos bancos em produção.

### Adicionado
- [16] Versão desatualizada não abre: `versao_minima` no `entrada\config.json` (`scripts\exigir_versao.bat`); o Vizzo mostra a versão exigida e o caminho do instalador. Com o app aberto, confere a cada 10 minutos.
- [16] Versão à vista na barra lateral e no login.
- [15] A migração une os dois bancos que estavam em uso (`Z:\Temporario\João Gabriel\Checklist de projetos issues` e `Z:\Desenvolvimento\Projetos\Vizzo\banco`) sem perder issues, comentários, anotações nem usuários, e bloqueia as pastas antigas para executáveis antigos não gravarem nelas.

### Corrigido
- O cadastro de obras deixava a `RELAÇÃO DE PROJETOS.xlsm` aberta até o coletor de lixo do Python passar.

## 2.0.0 (2026-12-16, não distribuída)

Atividades [15] Base de Dados x programas internos e [5] Aumentar a caixa de digitação.

### Alterado
- **Pasta de dados na base comum dos programas internos:** o banco sai de `Z:\Desenvolvimento\Projetos\Vizzo\banco` e vai para `Z:\Desenvolvimento\Dados\Vizzo` (`saida\` com o banco, `entrada\config.json`). Executáveis 1.x não abrem depois da migração; ver `docs/base_de_dados.md`.
- Repositório reorganizado no padrão da Cadari: código em `src/cadari_vizzo/`, telas em `interface/`, camada de dados em `dados/`, comandos em `scripts/`, regras do clash em `data/`.
- Endereços da rede trocáveis pelo `entrada\config.json`, sem gerar nova versão.
- Versão única em `__version__`, mostrada no título da janela, no instalador e no log diário (pasta `logs`).
- O núcleo não depende mais do tkinter; tema visual em `interface/tema.py`.

### Adicionado
- [5] Painel do PDF com as seções Problemas e Comentários; descrição do problema ocupa a altura livre, com até 500 caracteres e contador; caixa de resposta cresce com o texto.
- Ambientes de Produção (`Vizzo`) e Testes (`Vizzo_Testes`): o executável usa Produção, o código-fonte usa Testes; `[TESTES]` no título.
- Contrato de dados do Vizzo (`dados/contrato.py`) e documentação da base comum.
- Comentários limitados a 500 caracteres, com contador nas caixas de comentário; o limite da descrição ([5]) passa a vir do mesmo contrato de dados.
- `scripts\migrar_dados.bat` (migração do banco) e `scripts\atualizar_testes.bat` (Produção para Testes).

### Corrigido
- Os testes gravavam backups na pasta de backups do banco de produção; agora cada teste usa uma pasta temporária própria.
- Teste de "Ajuda e suporte" travava esperando a confirmação de abrir chamado.
- Versão de diagnóstico sem o dicionário do corretor ortográfico.

## 1.0.0 (2026-12-15)

### Adicionado
- Primeira versão no GitHub ([1]): validação de pranchas PDF, visualizador IFC, certificação por selo, Clash Detection, Dashboard, contas e perfis de acesso.
- [2] Uma janela do app por usuário; login salvo até o usuário sair; confirmação antes de abrir chamado e em ações sensíveis de usuários; tela de usuários responsiva.
- [2] Proteções do banco na rede: nada é gravado com a rede fora, backup antes de gravar e gravação atômica.
- [3] Identidade visual: barra superior em cartão, navegação com cache de telas, busca por CA ou nome da obra.
- [4] Esc volta para a ferramenta Selecionar; botão "?" com os atalhos do visualizador de PDF.
