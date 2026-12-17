"""Testes de cadari_vizzo.config e da separação núcleo x interface."""
import ast
import json
import os
import re
import tempfile

import cadari_vizzo
from cadari_vizzo import config

PASTA_PACOTE = os.path.dirname(cadari_vizzo.__file__)


def test_versao_segue_semver():
    assert re.fullmatch(r"\d+\.\d+\.\d+", cadari_vizzo.__version__)
    assert config.VERSAO == cadari_vizzo.__version__


def test_recurso_e_dado_apontam_para_assets_e_data_que_existem():
    assert os.path.isfile(config.recurso("icone_cadari_vizzo.ico"))
    assert os.path.isfile(config.dado("regras_clash.yaml"))


def test_carregar_config_sem_arquivo_devolve_vazio():
    assert config.carregar_config(os.path.join(tempfile.mkdtemp(), "config.json")) == {}


def test_carregar_config_le_o_json():
    caminho = os.path.join(tempfile.mkdtemp(), "config.json")
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump({"pasta_selos": "X:\\selos"}, f)
    assert config.carregar_config(caminho) == {"pasta_selos": "X:\\selos"}


def test_testes_rodam_fora_do_banco_de_producao():
    assert os.environ["CADARI_VIZZO_PASTA_DADOS"].startswith(tempfile.gettempdir())
    assert config.DB_DIR.startswith(tempfile.gettempdir())


def test_nucleo_nao_importa_tkinter():
    """Só cadari_vizzo/interface/ (e os pontos de entrada, que abrem a janela)
    podem importar tkinter ou a interface (padrão Cadari)."""
    ofensores = []
    for base, _, arquivos in os.walk(PASTA_PACOTE):
        if os.path.join(PASTA_PACOTE, "interface") in base:
            continue
        for nome in arquivos:
            if not nome.endswith(".py") or nome in ("__main__.py", "diagnostico.py"):
                continue
            caminho = os.path.join(base, nome)
            with open(caminho, encoding="utf-8") as f:
                arvore = ast.parse(f.read())
            for no in ast.walk(arvore):
                modulos = []
                if isinstance(no, ast.Import):
                    modulos = [a.name for a in no.names]
                elif isinstance(no, ast.ImportFrom) and no.module:
                    modulos = [no.module]
                if any(m.split(".")[0] == "tkinter" or m.startswith("cadari_vizzo.interface") for m in modulos):
                    ofensores.append(os.path.relpath(caminho, PASTA_PACOTE))
    assert ofensores == []
