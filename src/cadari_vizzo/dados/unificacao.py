"""Unificação de dois ou mais bancos do Vizzo num só, sem perder dados.

Usada na migração para a base comum, quando duas versões do Vizzo gravaram
em pastas diferentes ao mesmo tempo (o banco "se partiu"). Funções puras:
recebem listas já lidas, na ordem de prioridade (o primeiro é o banco mais
usado), e devolvem a lista unida e um relatório do que foi decidido.

Regras:
- **Issues** (por `id`): o mesmo problema nos dois bancos (mesma
  `data_criacao` e `criado_por`) fica com a versão de `data_modificacao`
  mais recente, mais os comentários do histórico que só existiam no outro.
  Problemas diferentes com o mesmo `id` (colisão) ficam os dois: o do
  banco de menor prioridade ganha um `id` novo.
- **Anotações** (por `id`): a mesma marcação (mesmo `tipo`, `autor`,
  `filepath` e `data`) fica com a versão alterada por último (`movido_em`,
  `removido_em` ou `data`); colisão ganha `id` novo, como nas issues.
- **Usuários** (por `nome_usuario`): fica o cadastro do último login (é a
  senha que a pessoa usou por último) e as sessões salvas dos dois.
- **Clashes**: se os bancos forem iguais, fica um; se diferirem, fica o do
  banco de maior prioridade e o relatório avisa.
"""
from dataclasses import dataclass, field
from datetime import datetime

_FORMATOS = ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%Y-%m-%d %H:%M:%S")


def _data(texto):
    for formato in _FORMATOS:
        try:
            return datetime.strptime((texto or "").strip(), formato)
        except ValueError:
            continue
    return datetime.min


@dataclass
class RelatorioUniao:
    """O que a unificação de um arquivo decidiu, para conferência."""

    total: int = 0
    por_origem: dict = field(default_factory=dict)     # origem -> itens que só existiam nela
    iguais: int = 0
    escolhidos: list = field(default_factory=list)     # (chave, origem escolhida, motivo)
    renumerados: list = field(default_factory=list)    # (origem, id antigo, id novo)
    avisos: list = field(default_factory=list)


def _unir_por_id(bancos, mesmo_item, mais_recente, juntar=None):
    """Núcleo comum de issues e anotações. `bancos`: [(origem, lista)]."""
    relatorio = RelatorioUniao()
    resultado = {}
    origem_de = {}
    pendentes = []  # colisões: (origem, item) que precisam de id novo
    for origem, itens in bancos:
        relatorio.por_origem.setdefault(origem, 0)
        for item in itens:
            chave = item.get("id")
            if chave not in resultado:
                resultado[chave] = item
                origem_de[chave] = origem
                continue
            atual = resultado[chave]
            if atual == item:
                relatorio.iguais += 1
            elif mesmo_item(atual, item):
                troca = mais_recente(item) > mais_recente(atual)
                novo, antigo = (item, atual) if troca else (atual, item)
                if juntar:
                    novo = juntar(novo, antigo)
                if troca:
                    origem_de[chave] = origem
                resultado[chave] = novo
                relatorio.escolhidos.append((chave, origem_de[chave], "versão mais recente"))
            else:
                pendentes.append((origem, item))
    # quem só existia num banco (contado antes das colisões)
    for chave, origem in origem_de.items():
        apareceu_em = [o for o, itens in bancos if any(i.get("id") == chave for i in itens)]
        if len(apareceu_em) == 1:
            relatorio.por_origem[origem] += 1
    proximo = max([k for k in resultado if isinstance(k, int)] + [0]) + 1
    for origem, item in pendentes:
        novo = dict(item)
        relatorio.renumerados.append((origem, item.get("id"), proximo))
        novo["id"] = proximo
        resultado[proximo] = novo
        proximo += 1
    lista = [resultado[k] for k in sorted(resultado, key=lambda k: (not isinstance(k, int), k))]
    relatorio.total = len(lista)
    return lista, relatorio


def _juntar_historico(novo, antigo):
    """Versão `novo` da issue com os comentários que só existiam em `antigo`."""
    historico = list(novo.get("historico") or [])
    faltando = [h for h in (antigo.get("historico") or []) if h not in historico]
    if not faltando:
        return novo
    novo = dict(novo)
    novo["historico"] = sorted(historico + faltando, key=lambda h: _data(h.get("data")))
    return novo


def unir_issues(bancos):
    """Une listas de issues ([(origem, lista)], em ordem de prioridade)."""
    return _unir_por_id(
        bancos,
        mesmo_item=lambda a, b: (a.get("data_criacao"), a.get("criado_por")) == (b.get("data_criacao"), b.get("criado_por")),
        mais_recente=lambda i: _data(i.get("data_modificacao") or i.get("data_criacao")),
        juntar=_juntar_historico,
    )


def unir_anotacoes(bancos):
    """Une listas de anotações de PDF ([(origem, lista)], em ordem de prioridade)."""
    campos = ("tipo", "autor", "filepath", "data")
    return _unir_por_id(
        bancos,
        mesmo_item=lambda a, b: all(a.get(c) == b.get(c) for c in campos),
        mais_recente=lambda a: max(_data(a.get("data")), _data(a.get("movido_em")), _data(a.get("removido_em"))),
    )


def unir_usuarios(bancos):
    """Une listas de usuários ([(origem, lista)], em ordem de prioridade)."""
    relatorio = RelatorioUniao()
    resultado = {}
    origem_de = {}
    for origem, itens in bancos:
        relatorio.por_origem.setdefault(origem, 0)
        for usuario in itens:
            chave = usuario.get("nome_usuario")
            if chave not in resultado:
                resultado[chave] = usuario
                origem_de[chave] = origem
                continue
            atual = resultado[chave]
            if atual == usuario:
                relatorio.iguais += 1
                continue
            if _data(usuario.get("data_ultimo_login")) > _data(atual.get("data_ultimo_login")):
                escolhido, outro = usuario, atual
                origem_de[chave] = origem
            else:
                escolhido, outro = atual, usuario
            escolhido = dict(escolhido)
            sessoes = list(escolhido.get("sessoes") or [])
            hashes = {s.get("hash") for s in sessoes}
            sessoes += [s for s in (outro.get("sessoes") or []) if s.get("hash") not in hashes]
            if sessoes:
                escolhido["sessoes"] = sessoes
            resultado[chave] = escolhido
            relatorio.escolhidos.append((chave, origem_de[chave], "último login"))
    for chave, origem in origem_de.items():
        if sum(1 for _o, itens in bancos if any(u.get("nome_usuario") == chave for u in itens)) == 1:
            relatorio.por_origem[origem] += 1
    lista = list(resultado.values())
    relatorio.total = len(lista)
    return lista, relatorio


def unir_clashes(bancos):
    """Clashes: um banco só. Se diferirem, fica o de maior prioridade."""
    relatorio = RelatorioUniao()
    escolhido = None
    for origem, dados in bancos:
        if escolhido is None:
            escolhido, relatorio.por_origem[origem] = dados, 0
        elif dados != escolhido:
            relatorio.avisos.append(f"db_clashes.json de {origem} difere; ficou o de {bancos[0][0]}.")
        else:
            relatorio.iguais += 1
    relatorio.total = len(escolhido) if hasattr(escolhido, "__len__") else 0
    return escolhido, relatorio


UNIR = {
    "db_issues.json": unir_issues,
    "db_anotacoes_pdf.json": unir_anotacoes,
    "db_usuarios.json": unir_usuarios,
    "db_clashes.json": unir_clashes,
}
