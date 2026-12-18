# [12] Vizzo x Verificar todos os documentos da pasta do projeto

## Pedido
Verificar todos os documentos da pasta do projeto, e não um de cada vez.

## O que existe
- `projeto_vrf.listar_documentos(pasta, tipo)` já lista os PDFs/IFCs da pasta VRF da obra/disciplina (sem subpastas), do mais novo para o mais antigo, com revisão e selo.
- A VRF mostra essa lista e abre um documento por vez (`TelaVerificacao._abrir`).

## Proposta
1. Botão **Verificar todos** na VRF: abre o visualizador com a lista inteira (lote) e a sessão preenchida.
2. No visualizador de PDF: navegação entre documentos do lote (anterior/próximo, atalho e lista lateral com o status de cada um: sem issues, com issues abertas, certificado).
3. Núcleo (testável, sem tela): `projeto_vrf.lote_de_verificacao(obra, disciplina)` que devolve os documentos e o resumo de issues/selo de cada um, reaproveitando `certificacao` e `utils.filtro_issues_pdf`.
4. Decidir com o Bruno: lote inclui subpastas? Só a última revisão de cada prancha?

## Como testar
- Núcleo: pasta temporária com PDFs de nomes/revisões diferentes → ordem e resumo esperados.
- Interface: abrir lote com 3 documentos e navegar até o último.

## Como ficou
- Decisões tomadas (dá para mudar se o Bruno preferir): o lote **não desce em subpastas** (as PAST/Ultrapassados ficam de fora, como na lista da VRF), leva **só a revisão mais alta de cada prancha** e só os **originais** (cópias certificadas `_INICIAIS_SELO` ficam de fora), em ordem de nome.
- Núcleo: `projeto_vrf.lote_de_verificacao(pasta, tipo)` e `projeto_vrf.situacao_no_lote(lote, issues)`.
- VRF (só PDF): com 2 ou mais pranchas, aparece "N pranchas para verificar · X já com cópia certificada" e o botão **Verificar todos**, que abre a primeira.
- Visualizador de PDF: "Documento 2 de 4" ao lado das páginas, com setas; teclas `]` e `[`; clicar no texto abre a lista do lote com a situação de cada um (issues abertas, certificado) e leva ao escolhido. Abrir um PDF fora do lote esconde a navegação; a troca de tema mantém o lote.
- IFC: sem lote por enquanto (carregar vários modelos é outro fluxo).
- Testes: `tests/test_lote_verificacao.py` e `tests/interface/test_verificar_todos.py`.

## Relação
[10] (páginas lado a lado, Bruno) mexe no mesmo visualizador: combinar a forma de abrir mais de um documento.
