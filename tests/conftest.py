"""Configuração comum dos testes.

- `src/` entra no caminho de import (o mesmo que PYTHONPATH=src).
- A pasta de dados (banco JSON) vai para uma pasta temporária ANTES de
  qualquer import de `cadari_vizzo.config`, e cada teste ainda recebe uma
  pasta própria: nenhum teste lê ou grava no banco de produção nem na
  pasta de backups da rede.
- Preferências locais (tema, último usuário, dicionário pessoal) vão para
  um arquivo temporário, nunca para o %APPDATA% de quem roda os testes, e
  cada teste começa sem nenhuma (senão o "Lembrar usuário" de um teste
  preencheria o login do próximo).
"""
import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

os.environ["CADARI_VIZZO_PASTA_DADOS"] = tempfile.mkdtemp(prefix="teste_cadari_dados_")
os.environ.setdefault("CADARI_VIZZO_PREFS",
                      os.path.join(tempfile.mkdtemp(prefix="teste_cadari_prefs_"), "preferencias.json"))


@pytest.fixture(autouse=True)
def _pasta_de_dados_por_teste(monkeypatch):
    """Cada teste recebe uma pasta de dados própria e vazia. Vários arquivos
    de teste trocam `config.DB_DIR` no nível do módulo; sem isto, o último
    importado vence para a sessão toda e o resultado depende da ordem."""
    from cadari_vizzo import config, utils

    # mkdtemp (e não tmp_path): o caminho começa igual a tempfile.gettempdir(),
    # que é o que as proteções dos testes conferem.
    pasta = tempfile.mkdtemp(prefix="teste_cadari_dados_")
    monkeypatch.setattr(config, "DB_DIR", pasta)
    monkeypatch.setattr(config, "DB_FILE", os.path.join(pasta, "db_issues.json"))
    monkeypatch.setattr(config, "BACKUP_DIR", None)
    monkeypatch.setattr(utils, "DB_DIR", pasta)
    monkeypatch.setattr(utils, "DB_FILE", os.path.join(pasta, "db_issues.json"))
    monkeypatch.setattr(utils, "ANOTACOES_FILE", os.path.join(pasta, "db_anotacoes_pdf.json"))
    yield


@pytest.fixture(autouse=True)
def _preferencias_limpas():
    caminho = os.environ["CADARI_VIZZO_PREFS"]
    if os.path.exists(caminho):
        os.remove(caminho)
    yield
