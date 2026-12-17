"""Testes de cadari_vizzo.dados.obras: leitura do cadastro de obras."""
import os
import tempfile

import pytest
from openpyxl import Workbook

from cadari_vizzo.dados.obras import ErroCadastroObras, ler_cadastro_obras, ler_linhas


def _linha(numero, nome="", cliente="", projetista=""):
    # colunas B a H: Nº, início, nome, comercial, cliente, desenhista, projetista
    return (numero, None, nome, None, cliente, None, projetista)


def test_descarta_cabecalho_vazios_e_repetidos_mantendo_a_ordem():
    cadastro = ler_linhas([_linha("Nº CADARI"), _linha("CA-2"), _linha(None), _linha("CA-1", "Torre", "X", "Bia"),
                           _linha("CA-2")])
    assert cadastro.numeros == ["CA-2", "CA-1"]
    assert cadastro.info["CA-1"] == {"nome": "Torre", "cliente": "X", "projetista": "Bia"}


def test_traco_vira_campo_vazio():
    assert ler_linhas([_linha("CA-1", "-", "-", "-")]).info["CA-1"] == {"nome": "", "cliente": "", "projetista": ""}


def test_le_a_planilha_a_partir_da_linha_7():
    livro = Workbook()
    planilha = livro.active
    planilha["B6"] = "CA-IGNORADA"
    planilha["B7"] = "Nº CADARI"
    planilha["B8"] = "CA-1439A"
    planilha["D8"] = "Residencial"
    caminho = os.path.join(tempfile.mkdtemp(), "obras.xlsx")
    livro.save(caminho)
    cadastro = ler_cadastro_obras(caminho)
    assert cadastro.numeros == ["CA-1439A"]
    assert cadastro.info["CA-1439A"]["nome"] == "Residencial"


def test_arquivo_ausente_levanta_erro_com_o_caminho():
    with pytest.raises(ErroCadastroObras, match="nao_existe.xlsm"):
        ler_cadastro_obras(os.path.join(tempfile.mkdtemp(), "nao_existe.xlsm"))


def test_planilha_fica_livre_depois_da_leitura():
    """Depois de ler, o arquivo pode ser renomeado (no Windows, um arquivo
    aberto não pode): a planilha da rede não fica presa pelo Vizzo."""
    livro = Workbook()
    livro.active["B7"] = "CA-1"
    caminho = os.path.join(tempfile.mkdtemp(), "obras.xlsm")
    livro.save(caminho)
    ler_cadastro_obras(caminho)
    os.rename(caminho, caminho + ".renomeado")
