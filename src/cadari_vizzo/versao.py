"""Versão do Cadari Vizzo e trava de versão desatualizada ([16]).

A versão mínima fica em `versao_minima` no entrada\\config.json da pasta de
dados (gravada por `python -m cadari_vizzo.dados.migracao exigir-versao`).
Um Vizzo mais antigo que ela não abre: mostra onde está o instalador.
"""
import re

_PADRAO = re.compile(r"^\s*v?(\d+)\.(\d+)\.(\d+)\s*$")


def interpretar(texto: str) -> tuple:
    """"2.1.0" -> (2, 1, 0). Levanta ValueError se não for MAIOR.MENOR.CORRECAO."""
    achado = _PADRAO.match(str(texto or ""))
    if not achado:
        raise ValueError(f"Versão inválida: {texto!r} (use o formato 2.1.0).")
    return tuple(int(parte) for parte in achado.groups())


def desatualizada(atual: str, minima) -> bool:
    """True se `atual` for mais antiga que `minima`. Sem mínima (vazia ou
    inválida), nunca bloqueia: um config.json com erro não pode parar a equipe."""
    if not minima:
        return False
    try:
        return interpretar(atual) < interpretar(minima)
    except ValueError:
        return False


def mensagem_desatualizada(atual: str, minima: str, instalador: str) -> str:
    """Texto mostrado quando o Vizzo aberto é mais antigo que o exigido."""
    return (f"Este Cadari Vizzo está desatualizado (versão {atual}).\n"
            f"A versão mínima em uso agora é a {minima}.\n\n"
            f"Feche e instale a versão nova:\n{instalador}")
