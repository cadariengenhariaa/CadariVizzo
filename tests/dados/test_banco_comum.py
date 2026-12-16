"""Testes da pasta de dados no formato da base comum (config.py):
ambientes, entrada\\ e saida\\."""
import importlib
import os
import sys
from unittest import mock

from cadari_vizzo import config


def _recarregar(**variaveis):
    limpas = {k: v for k, v in os.environ.items()
              if k not in ("CADARI_VIZZO_AMBIENTE", "CADARI_VIZZO_PASTA_DADOS")}
    limpas.update(variaveis)
    with mock.patch.dict(os.environ, limpas, clear=True):
        return importlib.reload(config)


def teardown_function(_funcao):
    importlib.reload(config)  # volta ao estado do conftest


def test_codigo_fonte_usa_testes_por_padrao():
    c = _recarregar()
    assert c.AMBIENTE == "testes"
    assert c.PASTA_DADOS == r"Z:\Desenvolvimento\Dados\Vizzo_Testes"


def test_executavel_usa_producao_por_padrao():
    with mock.patch.object(sys, "frozen", True, create=True), mock.patch.object(sys, "_MEIPASS", "x", create=True):
        c = _recarregar()
    assert c.AMBIENTE == "producao"
    assert c.PASTA_DADOS == r"Z:\Desenvolvimento\Dados\Vizzo"


def test_variavel_de_ambiente_escolhe_o_ambiente():
    assert _recarregar(CADARI_VIZZO_AMBIENTE="producao").AMBIENTE == "producao"


def test_banco_em_saida_e_config_em_entrada():
    c = _recarregar(CADARI_VIZZO_PASTA_DADOS=r"C:\copia")
    assert c.DB_DIR == r"C:\copia\saida"
    assert c.DB_FILE == r"C:\copia\saida\db_issues.json"
    assert c.ARQUIVO_CONFIG == r"C:\copia\entrada\config.json"
