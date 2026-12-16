# [13]. Vizzo x Tela cheia nos projetos

## Pedido
Modo de tela cheia que minimize os menus e aumente a área do documento.

## O que existe
- `AppCDE.tela_cheia` / `_aplicar_tela_cheia` (`interface/app.py`): os visualizadores já abrem escondendo a barra lateral e a superior.
- No PDF: `F11` alterna tela cheia e `L` o modo leitura (esconde ferramentas e painel); Esc sai dos dois ([4]). Está documentado no quadro de atalhos "?".

## Proposta
1. Botão visível de tela cheia no cabeçalho do visualizador (hoje só por F11/menu Exibir).
2. Tela cheia "de verdade" da janela (`attributes("-fullscreen", True)`), sem a barra do Windows, além de esconder cabeçalho e ferramentas, com uma barra flutuante mínima (página, zoom, sair).
3. Mesmo comportamento no visualizador IFC (`interface/ifc_viewer.py`).
4. Lembrar a escolha em `preferencias.py`.

## Como testar
Teste de interface: alternar e conferir que barras/ferramentas saem do `pack` e voltam; Esc sai.
