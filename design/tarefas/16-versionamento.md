# [16] Vizzo x Ajustar versionamento do programa

## Pedido
Mostrar ao usuário qual versão ele está usando.

## Já feito na reestruturação ([15], versão 2.0.0)
- Versão única em `src/cadari_vizzo/__init__.py` (`__version__`), igual ao topo do `CHANGELOG.md`.
- Título da janela: `Cadari Vizzo 2.0.0 — Visualizador de Projetos` (`interface/app.py`).
- Instalador recebe a versão do `scripts\gerar_executavel.bat`; `.zip` sai como `CadariVizzo-vX.Y.Z.zip`.
- Primeira linha do log de cada dia: `Cadari Vizzo X.Y.Z iniciado`.

## Resolvido na 2.1.0
- Versão visível no rodapé da barra lateral (`interface/shell.py`) e no cartão de login (`interface/dialogos_conta.py`).
- **Trava de versão desatualizada:** `versao_minima` no `entrada\config.json` da Produção (`scripts\exigir_versao.bat`). Na abertura (`__main__.py`) e a cada 10 minutos com o app aberto (`AppCDE._conferir_versao`), um Vizzo mais antigo mostra a versão exigida e o caminho do instalador e fecha. Regra em `cadari_vizzo/versao.py`; aviso em `interface/aviso_versao.py`.
- Executáveis anteriores à 2.1.0 não têm a trava: eles param porque a migração bloqueia as pastas antigas (ver docs/base_de_dados.md).

## Como foi testado
`tests/test_versao.py` (comparação de versões, config relido, abertura bloqueada e liberada) e `tests/interface/test_versao_na_tela.py` (versão na barra lateral e no título, app aberto fecha quando a mínima sobe).
