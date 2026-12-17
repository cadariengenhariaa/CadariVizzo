"""Contrato de dados do Cadari Vizzo: quais arquivos o programa lê e grava,
em que subpasta da pasta de dados (`entrada` ou `saida`), o formato e os
limites de cada campo.

É a parte do Vizzo no contrato da base comum dos programas internos
(docs/base_de_dados.md). Outro programa que precise ler um dado do Vizzo
deve partir daqui, e não do código das telas.
"""
from dataclasses import dataclass

# Sobe quando um arquivo muda de forma incompatível (campo renomeado,
# removido ou com outro tipo). Campo novo e opcional não muda a versão.
VERSAO_ESQUEMA = 1

# Limites de caracteres combinados com o PM em 2026-12-16: a descrição de um
# problema novo ([5]) e cada comentário do histórico de uma issue ([15]).
LIMITE_DESCRICAO = 500
LIMITE_COMENTARIO = 500


@dataclass(frozen=True)
class ArquivoDados:
    """Um arquivo da pasta de dados."""

    nome: str
    subpasta: str  # "entrada" (o programa lê) ou "saida" (o programa grava)
    formato: str
    conteudo: str


ARQUIVOS = {
    "config": ArquivoDados("config.json", "entrada", "objeto JSON",
                           "Endereços da rede e conta inicial (ver config.example.json)"),
    "issues": ArquivoDados("db_issues.json", "saida", "lista JSON",
                           "Issues de PDF e IFC, com histórico de comentários"),
    "usuarios": ArquivoDados("db_usuarios.json", "saida", "lista JSON",
                             "Contas, hash e sal de senha, papéis, setores e sessões salvas"),
    "clashes": ArquivoDados("db_clashes.json", "saida", "objeto JSON",
                            "Resultados do Clash Detection por revisão"),
    "anotacoes": ArquivoDados("db_anotacoes_pdf.json", "saida", "lista JSON",
                              "Desenhos, selos e marcações livres das pranchas"),
}

# Arquivos do banco (gravados pelo programa), na ordem de migração.
ARQUIVOS_BANCO = tuple(a.nome for a in ARQUIVOS.values() if a.subpasta == "saida")


class ComentarioInvalido(ValueError):
    """Comentário vazio ou acima de LIMITE_COMENTARIO caracteres."""


def validar_comentario(texto: str) -> str:
    """Devolve o comentário sem espaços nas pontas, ou levanta
    ComentarioInvalido se estiver vazio ou passar de LIMITE_COMENTARIO."""
    texto = (texto or "").strip()
    if not texto:
        raise ComentarioInvalido("O comentário está vazio.")
    if len(texto) > LIMITE_COMENTARIO:
        raise ComentarioInvalido(
            f"O comentário tem {len(texto)} caracteres; o limite é {LIMITE_COMENTARIO}.")
    return texto


def novo_comentario(texto: str, autor: str, data: str) -> dict:
    """Entrada do histórico de uma issue no formato gravado em db_issues.json:
    {"data": "dd/mm/aaaa hh:mm", "texto": ..., "autor": ...}."""
    return {"data": data, "texto": validar_comentario(texto), "autor": autor or ""}
