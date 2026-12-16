# 0002. Front do Vizzo em HTML/JS (pywebview + WebView2)

**Data:** 2026-12-16
**Situação:** proposta (no radar, aguardando priorização)

## Contexto
As telas do Vizzo são tkinter: cerca de 13 mil linhas em `interface/`, com componentes desenhados à mão (`componentes.py`) para imitar o protótipo do Figma, e visualizadores grandes (`pdf_viewer.py` com 1.778 linhas, `ifc_viewer.py` com 2.236). Outros programas da Cadari já usam HTML/CSS/JS: o Syncro abre janelas HTML no WebView2 (decisão 0005 do Syncro), com tema e componentes em `syncro.css`/`syncro.js`.

Sobre os travamentos:
- **Zoom do PDF ([6]):** `PDFViewerFrame.render_page` renderiza a página inteira no zoom atual com PyMuPDF (`get_pixmap`), na thread da tela, e recria a imagem do canvas. Numa prancha A0 com zoom alto, isso gera imagens enormes a cada passo. A lentidão vem do jeito de renderizar, não só do tkinter: dá para melhorar já (renderizar em segundo plano, por blocos, só a área visível) sem trocar o front.
- **tkinter** tem só uma thread de tela, desenha tudo em CPU e não tem aceleração de GPU para imagens grandes nem para 3D (o 3D usa VTK embutido).

## Decisão proposta
1. **Manter o núcleo em Python.** A reestruturação da [15] separou núcleo e interface, e o núcleo não importa tkinter (garantido por teste). Banco, regras, clash, relatórios e PyMuPDF continuam iguais.
2. **Trocar só a interface** por páginas HTML/CSS/JS numa janela **pywebview**, que usa o **WebView2** (o mesmo motor do Syncro). O JS chama o Python por `window.pywebview.api.<metodo>()`, como a ponte `Syncro.chamar` do Syncro.
3. **Mesma identidade visual do Syncro:** reaproveitar a paleta e os componentes de `syncro.css` (temas Branco, Preto e Azul) numa base comum dos programas da Cadari.
4. **Visualizadores:**
   - PDF: **pdf.js** (renderização por blocos com GPU, zoom fluido, camada de texto); marcações em SVG/canvas por cima. A exportação anotada continua no Python (`pdf_exportacao.py`).
   - IFC: **web-ifc + three.js** (That Open Engine) no navegador; o motor de clash continua em Python e manda só os resultados para a tela.
5. **Tudo local:** bibliotecas JS e fontes vão dentro do executável, sem CDN, para funcionar sem internet.

## Plano em fases
1. **Fundação:** janela pywebview, ponte Python↔JS, base visual, login e Início em HTML. O tkinter continua para o resto. Primeira tela nova candidata: o checklist ([14]).
2. **PDF:** visualizador em pdf.js. Resolve [6] e facilita [10] (páginas lado a lado) e [13] (tela cheia).
3. **Telas de lista:** Meus projetos, VRF, Consulta, Painel, Dashboard (gráficos em JS).
4. **IFC e Clash** em web-ifc/three.js. Sai o VTK.
5. Remover o tkinter.

## Alternativas consideradas
- **Continuar em tkinter e otimizar:** menor custo imediato; resolve o zoom com renderização em segundo plano, mas não resolve o visual nem o 3D.
- **Electron ou Tauri:** precisam de Node/Rust e de outro processo para falar com o Python; o pywebview mantém tudo em um executável Python.
- **PySide6/Qt:** front nativo e rápido, mas outra tecnologia além do HTML que o time já usa no Syncro.

## Consequências
- Telas novas viram `.html` + `.js` em `src/cadari_vizzo/web/` e uma classe Python de API registrada na janela.
- Depende do Microsoft Edge WebView2 Runtime (já vem no Windows 10 atualizado e no 11).
- Durante a migração convivem tkinter e HTML; cada fase é uma entrega usável.
- Esforço grande nas fases 2 e 4. Vale começar pela fase 1 e decidir as próximas com base nela.
