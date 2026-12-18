# [9] Vizzo x Clique com o scroll do mouse ativa Selecionar

## Pedido
Clicar com o botão do meio ativa a ferramenta Selecionar.

## O que existe
- PDF (`interface/pdf_viewer.py`): ferramenta Selecionar = `"pan"` (`set_tool("pan")`), atalho `V`. O canvas não usa o botão do meio hoje (só `<ButtonPress-1>`, rodinha para rolar/zoom).
- IFC (`interface/ifc_viewer.py`): o botão do meio já vai para o VTK (`MiddleButtonPressEvent`, usado para arrastar a câmera). Lá a ferramenta equivalente é Orbitar.

## Proposta
1. PDF: `canvas.bind("<ButtonRelease-2>", ...)` → mesmo caminho do Esc (`_voltar_para_selecionar`), sem rolar a página.
2. Clique simples ativa Selecionar; arrastar com o botão do meio pode virar "mover a prancha" (padrão de PDF/CAD). Decidir com o Bruno.
3. IFC: só trocar para Orbitar no clique sem arraste, para não quebrar o pan do VTK.

## Relação
[8] (Bruno) troca o atalho de teclado do Selecionar: alinhar o texto do quadro de atalhos "?" (`ATALHOS_TECLADO`).

## Como testar
Teste de interface: ativar a ferramenta Comentar, gerar `<ButtonRelease-2>` no canvas e conferir `current_tool == "pan"`.

## Como ficou
- PDF: o clique com o botão do meio volta para Selecionar e cancela comentário com local marcado e medição, como o Esc. Arrastar com o botão do meio move a prancha com qualquer ferramenta, sem trocá-la. Movimento de até 4 px ainda conta como clique.
- Quadro de atalhos (?): linhas "Clique na roda" e "Arrastar com a roda".
- IFC: sem mudança; o botão do meio continua movendo a câmera (VTK).
- Testes: `tests/interface/test_botao_do_meio.py`.
