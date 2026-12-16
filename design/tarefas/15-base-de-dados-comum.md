# [15]. Base de dados x programas internos

## Pedido
Verificar a arquitetura de uma base de dados comum para os programas internos: entradas, saídas e unificação.

## Situação atual (levantamento inicial)
| Programa | Onde guarda | Formato |
|---|---|---|
| Cadari Vizzo | `Z:\Desenvolvimento\Projetos\Vizzo\banco` | JSON por assunto (issues, usuários, clashes, anotações) com backup e gravação atômica (`banco_json.py`) |
| Syncro | pasta local e rede (config, log de uso) | `config.json`, log `.jsonl` por usuário/mês |
| Fontes comuns | `Z:\Publico\RELAÇÃO DE PROJETOS.xlsm` | Planilha lida por Vizzo e Syncro |

Pontos em comum: cadastro de obras (CA-), usuários/contas e disciplinas aparecem em mais de um programa, cada um com sua cópia.

## Perguntas para a análise
1. O que precisa ser compartilhado: obras, pessoas e contas, disciplinas, logs de uso, issues?
2. Volume e concorrência: quantas pessoas gravam ao mesmo tempo? JSON na rede já precisa de mesclagem (`utils.mesclar_issues`).
3. Opções:
   - **A. Arquivos na rede, contrato comum:** um esquema JSON documentado por entidade, numa pasta `Z:\...\dados_comuns`. Barato, sem servidor, mas concorrência e consulta continuam limitadas.
   - **B. SQLite na rede:** consultas melhores, mas não é seguro com várias pessoas gravando por compartilhamento SMB.
   - **C. Banco com servidor (PostgreSQL) + API pequena:** concorrência e permissões de verdade, uma fonte para todos os programas (Python e C#). Exige um servidor e quem cuide dele.
4. Login único: o Vizzo e o Syncro têm contas próprias; uma base comum de usuários resolveria os dois.

## Próximo passo
Fechar a lista de entidades comuns com o TI e escrever a decisão em `design/decisoes/`, com um módulo de acesso (`dados_comuns`) que os programas usem no lugar de ler arquivos direto.
