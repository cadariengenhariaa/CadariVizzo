# [15] Base de dados x programas internos

## Pedido
Verificar a arquitetura de uma base de dados comum para os programas internos: entradas, saídas e unificação.

## Resolução
Resolvida na versão 2.0.0. Decisão: [0003. Base de dados comum dos programas internos](../decisoes/0003-base-de-dados-comum.md). Documentação: [docs/base_de_dados.md](../../docs/base_de_dados.md).

- Base comum em `Z:\Desenvolvimento\Dados\<Programa>`, com `entrada\` e `saida\` e ambiente `_Testes`, como o CadariChamados já faz.
- Vizzo migra para `Z:\Desenvolvimento\Dados\Vizzo` (`scripts\migrar_dados.bat`) e ganha o ambiente `Vizzo_Testes`.
- Camada de dados do Vizzo em `src/cadari_vizzo/dados/`: contrato de arquivos e limites (comentário com até 500 caracteres), cadastro de obras, banco JSON e migração.
- Próximo passo, fora desta atividade: pasta `Comum` com pessoas, contas e disciplinas quando o TI unificar o login entre Vizzo e Syncro.
