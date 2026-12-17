"""Testes de cadari_vizzo.dados.migracao: banco antigo -> base comum e
Produção -> Testes. Só com pastas temporárias."""
import json
import os
import tempfile

import pytest

from cadari_vizzo.dados import migracao


def _escrever(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f)


def _ler(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def banco_antigo():
    pasta = tempfile.mkdtemp(prefix="vizzo_antigo_")
    _escrever(os.path.join(pasta, "db_issues.json"), [{"id": 1}])
    _escrever(os.path.join(pasta, "db_usuarios.json"), [{"nome_usuario": "ana"}])
    _escrever(os.path.join(pasta, "config.json"), {"pasta_selos": "X:\\selos"})
    _escrever(os.path.join(pasta, "backups", "db_issues_20261201_100000.json"), [])
    return pasta


def test_migrar_copia_banco_para_saida_e_config_para_entrada(banco_antigo):
    destino = os.path.join(tempfile.mkdtemp(), "Vizzo")
    migracao.migrar(banco_antigo, destino)
    assert _ler(os.path.join(destino, "saida", "db_issues.json")) == [{"id": 1}]
    assert _ler(os.path.join(destino, "saida", "db_usuarios.json")) == [{"nome_usuario": "ana"}]
    assert os.path.isfile(os.path.join(destino, "saida", "backups", "db_issues_20261201_100000.json"))
    assert _ler(os.path.join(destino, "entrada", "config.json")) == {"pasta_selos": "X:\\selos"}
    assert os.path.isfile(os.path.join(destino, migracao.LEIA_ME))


def test_migrar_desativa_a_pasta_antiga_sem_apagar_nada(banco_antigo):
    migracao.migrar(banco_antigo, os.path.join(tempfile.mkdtemp(), "Vizzo"))
    assert not os.path.exists(os.path.join(banco_antigo, "db_issues.json"))
    assert _ler(os.path.join(banco_antigo, "db_issues.json.migrado")) == [{"id": 1}]
    assert os.path.isfile(os.path.join(banco_antigo, migracao.AVISO_MIGRADO))
    assert os.path.isdir(os.path.join(banco_antigo, "backups"))


def test_migrar_recusa_destino_que_ja_tem_banco(banco_antigo):
    destino = os.path.join(tempfile.mkdtemp(), "Vizzo")
    _escrever(os.path.join(destino, "saida", "db_issues.json"), [{"id": 99}])
    with pytest.raises(migracao.ErroMigracao):
        migracao.migrar(banco_antigo, destino)
    assert _ler(os.path.join(destino, "saida", "db_issues.json")) == [{"id": 99}]
    assert os.path.isfile(os.path.join(banco_antigo, "db_issues.json"))


def test_migrar_recusa_origem_sem_banco():
    with pytest.raises(migracao.ErroMigracao):
        migracao.migrar(tempfile.mkdtemp(), os.path.join(tempfile.mkdtemp(), "Vizzo"))


def test_atualizar_testes_copia_producao_para_testes(banco_antigo):
    producao = os.path.join(tempfile.mkdtemp(), "Vizzo")
    migracao.migrar(banco_antigo, producao, desativar_origem=False)
    testes = os.path.join(tempfile.mkdtemp(), "Vizzo_Testes")
    _escrever(os.path.join(testes, "saida", "db_issues.json"), [{"id": 7}])
    migracao.atualizar_testes(producao, testes)
    assert _ler(os.path.join(testes, "saida", "db_issues.json")) == [{"id": 1}]
    assert _ler(os.path.join(testes, "entrada", "config.json")) == {"pasta_selos": "X:\\selos"}


def test_atualizar_testes_recusa_mesma_pasta(banco_antigo):
    with pytest.raises(migracao.ErroMigracao):
        migracao.atualizar_testes(banco_antigo, banco_antigo)
