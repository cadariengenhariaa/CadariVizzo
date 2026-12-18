# [11] Vizzo x Corrigir retorno da VRF

## Problema
Na tela Verificações (VRF), depois de abrir um documento, "voltar" leva para Meus projetos / prancha, e não para a VRF.

## Causa
- `TelaVerificacao._abrir` (`interface/tela_verificacao.py`) chama `app.abrir_documento(...)`, que abre o visualizador sem guardar de onde veio.
- O menu do visualizador de PDF tem o destino fixo: `"Voltar para Meus projetos"` → `app.abrir_tela_projetos_pdf` (`interface/pdf_viewer.py`, `_menu_usuario`).
- O IFC segue o mesmo padrão (`abrir_tela_visualizador_ifc`).

## Proposta
1. Em `AppCDE.abrir_documento`, receber `origem` (uma função que reabre a tela de origem, como o `_reabrir_ultima_tela` que a VRF já define) e guardar em `self.origem_visualizador`.
2. A VRF passa `origem=lambda: app.abrir_tela_verificacao(tipo_doc, obra)`; Meus projetos passa a sua.
3. No visualizador, o item vira `"Voltar"` com o nome da origem ("Voltar para Verificações") e chama `app.origem_visualizador` (padrão: Meus projetos).
4. Esc em Selecionar, fora da tela cheia, pode usar o mesmo retorno (combinar com [4]/[8]).

## Como testar
Teste de interface: abrir pela VRF, acionar o "Voltar" e conferir `app.navegacao_ativa == ("vrf", None)`; idem por Meus projetos.

## Como ficou
- Mais simples que a proposta: cada tela de lista já se registra em `AppCDE._reabrir_ultima_tela` (usado para reabrir a tela ao trocar o tema), e os visualizadores não mudam esse registro. Então ele já é a tela de origem. Cada tela agora guarda também o nome (`_nome_ultima_tela`).
- `AppCDE.voltar_do_visualizador()` reabre a origem e `AppCDE.rotulo_voltar` dá o texto do menu ("Voltar para Verificações", "Voltar para Meus projetos", "Voltar para Consulta"...). PDF e IFC usam os dois.
- A VRF volta na obra do último documento aberto (a da sessão).
- O item 4 (Esc voltar para a origem) ficou de fora: o Esc já sai do modo leitura e da tela cheia.
- Testes: `tests/interface/test_retorno_do_visualizador.py`.
