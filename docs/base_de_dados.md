# Base de dados

O Vizzo segue a base de dados comum dos programas internos da Cadari (decisão [0003](../design/decisoes/0003-base-de-dados-comum.md)).

## Onde ficam os dados

```
Z:\Desenvolvimento\Dados\
├── Chamados\  Chamados_Testes\     # CadariChamados
├── Vizzo\                          # Cadari Vizzo, Produção
│   ├── LEIA-ME.txt
│   ├── entrada\
│   │   └── config.json             # endereços da rede (opcional)
│   └── saida\
│       ├── db_issues.json
│       ├── db_usuarios.json
│       ├── db_clashes.json
│       ├── db_anotacoes_pdf.json
│       └── backups\                # cópia antes de cada gravação
└── Vizzo_Testes\                   # mesma estrutura, ambiente de Testes
```

Regra para todos os programas: uma pasta por programa, `entrada\` com o que alimenta o programa e `saida\` com o que ele produz, e uma pasta `_Testes` para testar. Nada disso vai para o GitHub.

## Ambientes

| Ambiente | Pasta | Quem usa |
|---|---|---|
| Produção | `Z:\Desenvolvimento\Dados\Vizzo` | o executável distribuído |
| Testes | `Z:\Desenvolvimento\Dados\Vizzo_Testes` | quem roda pelo código (`scripts\executar.bat`) |

- Trocar de ambiente: `set CADARI_VIZZO_AMBIENTE=producao` (ou `testes`) antes de abrir.
- Usar uma cópia local: `set CADARI_VIZZO_PASTA_DADOS=C:\copia` (com `entrada\` e `saida\` dentro).
- Em Testes, o título da janela termina com `[TESTES]`.
- Atualizar Testes com os dados de Produção: `scripts\atualizar_testes.bat`. Nunca no sentido contrário.

## Contrato de dados do Vizzo

Definido em `src/cadari_vizzo/dados/contrato.py` (versão do esquema: 1).

| Arquivo | Subpasta | Formato | Conteúdo |
|---|---|---|---|
| `config.json` | entrada | objeto JSON | Endereços da rede e conta inicial (modelo: `config.example.json`) |
| `db_issues.json` | saida | lista JSON | Issues de PDF e IFC, com histórico de comentários |
| `db_usuarios.json` | saida | lista JSON | Contas, hash e sal de senha, papéis, setores e sessões salvas |
| `db_clashes.json` | saida | objeto JSON | Resultados do Clash Detection por revisão |
| `db_anotacoes_pdf.json` | saida | lista JSON | Desenhos, selos e marcações livres das pranchas |

**Limites de texto** (`LIMITE_DESCRICAO` e `LIMITE_COMENTARIO` no contrato), combinados com o PM:

- **Descrição** de um problema novo no visualizador de PDF: até 500 caracteres, com contador ([5]).
- **Comentário** (item de `historico` de uma issue, `{"data": "dd/mm/aaaa hh:mm", "texto": ..., "autor": ...}`): até 500 caracteres, com contador "n/500" nas caixas de comentário e validação no núcleo (`utils.registrar_comentario`) ([15]).

Textos antigos maiores continuam como estão.

A versão do esquema só sobe quando um arquivo muda de forma incompatível (campo renomeado, removido ou com outro tipo). Campo novo e opcional não muda a versão.

## Entradas comuns a vários programas

| Dado | Fonte | Quem lê | No Vizzo |
|---|---|---|---|
| Cadastro de obras | `Z:\Publico\RELAÇÃO DE PROJETOS.xlsm` (coluna B a partir da linha 7) | Vizzo, Syncro, Gerador de Lista | `dados/obras.py` |
| Pastas das obras | `Z:\Projetos\Ativos\<Nº Cadari>` | Vizzo | `projeto_vrf.py` |
| Selos de aprovação | `Z:\Biblioteca\Padronização\Cadari\SELOS` | Vizzo | `certificacao.py` |

## Regras de gravação

Todo arquivo de `saida\` é gravado por `dados/banco_json.py`:

1. Pasta inacessível (rede fora): nada é gravado e o usuário é avisado.
2. Backup em `saida\backups\` antes de gravar (no máximo um a cada 10 minutos por arquivo, até 50).
3. Gravação atômica: escreve um `.tmp` e troca, para nunca deixar o arquivo pela metade.
4. Issues são mescladas com o que está na rede antes de gravar (`utils.mesclar_issues`), porque várias pessoas gravam o mesmo arquivo.

## Versão mínima ([16])

O `entrada\config.json` da Produção tem a chave `versao_minima`. Um Vizzo mais antigo que ela não abre: mostra a versão dele, a exigida e o caminho do instalador (`instalador` no config.json; padrão `Z:\Biblioteca\Padronização\Cadari\Cadari Vizzo\CadariVizzo_Setup.exe`), e oferece abrir a pasta. Com o app aberto, a versão é conferida a cada 10 minutos; se passar a ser exigida uma versão nova, o Vizzo avisa e fecha (cada ação já foi gravada na hora).

Para exigir uma versão, depois de copiar o instalador novo para a rede:

```bat
scripts\exigir_versao.bat 2.1.0
```

Sem `versao_minima` (ou com valor inválido), nada é bloqueado.

## Migração (versão 2.1.0)

Até a 2.1.0 havia **dois bancos em uso ao mesmo tempo**, porque cada versão gravava num lugar:

| Pasta antiga | Quem gravava |
|---|---|
| `Z:\Temporario\João Gabriel\Checklist de projetos issues` | executável de outubro (versão [1]) |
| `Z:\Desenvolvimento\Projetos\Vizzo\banco` | executáveis da [2] em diante |

`scripts\migrar_dados.bat` une os dois em `Z:\Desenvolvimento\Dados\Vizzo` (regras em `src/cadari_vizzo/dados/unificacao.py`):

- **issues:** a mesma issue nos dois fica com a versão editada por último e com todos os comentários; ids repetidos de issues diferentes ganham id novo;
- **anotações:** a mesma marcação fica com a versão alterada por último; colisão ganha id novo;
- **usuários:** fica o cadastro do último login (a senha usada por último) e as sessões salvas dos dois;
- **clashes:** idênticos nos dois.

Passo a passo, uma vez:

1. Todos fecham o Vizzo.
2. `scripts\migrar_dados.bat` e confirmar. Ele:
   1. **congela:** renomeia as pastas antigas para `<nome>_MIGRADO_<data>`. Se alguém ainda estiver com o Vizzo aberto, o Windows recusa e **nada é alterado**; peça para fechar e rode de novo;
   2. **une** os bancos e grava em `saida\`; os originais e os backups antigos ficam em `saida\backups\migracao_<data>\` (os 4 backups de teste gravados por engano em 16/12 ficam de fora);
   3. grava a versão mínima no `entrada\config.json`;
   4. **bloqueia:** no lugar de cada pasta antiga fica um arquivo com o mesmo nome, explicando a mudança. Os executáveis antigos não conseguem recriar a pasta e não gravam mais no lugar errado. Nada é apagado: as pastas `_MIGRADO_` continuam com tudo.
   Se algo falhar no meio, a migração se desfaz sozinha e as pastas voltam ao nome original.
3. Distribuir o executável 2.1.0 (instalador em `Z:\Biblioteca\Padronização\Cadari\Cadari Vizzo`).
4. Criar o ambiente de Testes: `scripts\atualizar_testes.bat`.

Para desfazer à mão: apagar o arquivo de bloqueio e renomear a pasta `_MIGRADO_` de volta.
