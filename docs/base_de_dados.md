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

## Migração para a 2.0.0

Até a 1.x o banco ficava em `Z:\Desenvolvimento\Projetos\Vizzo\banco`. Na distribuição da 2.0.0, uma vez:

1. Peça para a equipe fechar o Vizzo.
2. Rode `scripts\migrar_dados.bat` e confirme. Ele:
   - copia `db_*.json` e `backups\` para `Z:\Desenvolvimento\Dados\Vizzo\saida\` e o `config.json` para `entrada\`;
   - renomeia os arquivos da pasta antiga para `*.migrado` e deixa um `MIGRADO_PARA.txt`. Nada é apagado.
   - recusa se o destino já tiver um banco.
3. Distribua o executável 2.0.0. Um executável antigo não consegue mais entrar (não acha o banco de usuários e pede para restaurar o backup), então não grava no lugar errado.
4. Crie o ambiente de Testes: `scripts\atualizar_testes.bat`.
