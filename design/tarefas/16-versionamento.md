# [16]. Vizzo x Ajustar versionamento do programa

## Pedido
Mostrar ao usuário qual versão ele está usando.

## Já feito na reestruturação ([15], versão 2.0.0)
- Versão única em `src/cadari_vizzo/__init__.py` (`__version__`), igual ao topo do `CHANGELOG.md`.
- Título da janela: `Cadari Vizzo 2.0.0 — Visualizador de Projetos` (`interface/app.py`).
- Instalador recebe a versão do `scripts\gerar_executavel.bat`; `.zip` sai como `CadariVizzo-vX.Y.Z.zip`.
- Primeira linha do log de cada dia: `Cadari Vizzo X.Y.Z iniciado`.

## Falta (proposta)
1. Texto discreto `v2.0.0` no rodapé da barra lateral (`interface/shell.py`, `BarraLateral`), com `config.VERSAO`.
2. Mesmo texto no canto da tela de login (`interface/dialogos_conta.py`, `DialogLogin`), para o print de chamado já mostrar a versão.
3. Opcional: aviso "há uma versão nova" comparando `__version__` com um `versao.txt` na pasta do instalador na rede.

## Como testar
- `tests/test_config.py` já confere que a versão segue `X.Y.Z`.
- Teste de interface: montar `BarraLateral` e procurar um rótulo com `config.VERSAO`.
