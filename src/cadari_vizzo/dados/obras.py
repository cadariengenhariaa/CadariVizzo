"""Leitura do cadastro de obras (`RELAÇÃO DE PROJETOS.xlsm`), entrada comum
do Vizzo, do Syncro e do Gerador de Lista de Material.

Colunas usadas, a partir da linha 7: B Nº CADARI, D nome do projeto,
F cliente, H projetista. O cabeçalho "Nº CADARI" é descartado; valores
repetidos aparecem uma vez só, na ordem da planilha.
"""
import os
from dataclasses import dataclass, field

LINHA_INICIAL = 7
_CABECALHOS = ("NCADARI", "N°CADARI", "NºCADARI")


class ErroCadastroObras(Exception):
    """O cadastro de obras não pôde ser lido (rede fora, arquivo aberto, biblioteca ausente)."""


@dataclass
class CadastroObras:
    """Obras do cadastro: `numeros` na ordem da planilha e `info` por número
    ({"nome", "cliente", "projetista"})."""

    numeros: list = field(default_factory=list)
    info: dict = field(default_factory=dict)


def _limpar(valor) -> str:
    return str(valor).strip() if valor not in (None, "-") else ""


def ler_linhas(linhas) -> CadastroObras:
    """Monta o cadastro a partir das linhas da planilha (colunas B a H)."""
    cadastro = CadastroObras()
    for linha in linhas:
        numero = str(linha[0]).strip() if linha and linha[0] is not None else ""
        if not numero or numero.upper().replace(".", "").replace(" ", "") in _CABECALHOS:
            continue
        if numero in cadastro.info:
            continue
        cadastro.numeros.append(numero)
        cadastro.info[numero] = {"nome": _limpar(linha[2]), "cliente": _limpar(linha[4]),
                                 "projetista": _limpar(linha[6])}
    return cadastro


def ler_cadastro_obras(caminho: str) -> CadastroObras:
    """Lê o cadastro de obras do arquivo `caminho` (.xlsm/.xlsx)."""
    try:
        from openpyxl import load_workbook
    except ImportError as erro:
        raise ErroCadastroObras("A biblioteca openpyxl não está instalada.") from erro
    if not os.path.exists(caminho):
        raise ErroCadastroObras(f"Não foi possível encontrar:\n{caminho}\n\n"
                                "Verifique a conexão com a rede (unidade Z:).")
    try:
        # Sem keep_vba: só leitura; com ele o openpyxl deixa o .xlsm aberto até o
        # coletor de lixo passar, segurando a planilha na rede.
        livro = load_workbook(caminho, data_only=True, read_only=True)
        try:
            planilha = livro.active
            return ler_linhas(planilha.iter_rows(min_row=LINHA_INICIAL, min_col=2, max_col=8,
                                                 values_only=True))
        finally:
            livro.close()
    except ErroCadastroObras:
        raise
    except Exception as erro:
        raise ErroCadastroObras(f"Falha ao abrir {caminho}\n\nErro: {erro}") from erro
