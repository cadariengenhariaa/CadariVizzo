"""Testes de cadari_vizzo.dados.migracao: dois bancos antigos -> base comum,
bloqueio das pastas antigas, desfazer em caso de falha, Produção -> Testes
e versão mínima. Só com pastas temporárias."""
import json
import os
import tempfile
from datetime import datetime
from unittest import mock

import pytest

from cadari_vizzo.dados import migracao

AGORA = datetime(2026, 12, 17, 12, 0, 0)


def _escrever(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f)


def _ler(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _issue(i, criacao="01/12/2026 10:00:00", mod="01/12/2026 10:00:00", **extra):
    return {"id": i, "titulo": f"Issue {i}", "criado_por": "Ana", "data_criacao": criacao,
            "data_modificacao": mod, "historico": [], **extra}


@pytest.fixture
def dois_bancos():
    """Situação real de 17/12/2026: Temporario (mais usado) e Projetos."""
    raiz = tempfile.mkdtemp(prefix="vizzo_antigos_")
    temporario = os.path.join(raiz, "Checklist de projetos issues")
    projetos = os.path.join(raiz, "banco")
    _escrever(os.path.join(temporario, "db_issues.json"),
              [_issue(1), _issue(2, mod="10/12/2026 09:00:00"), _issue(3)])
    _escrever(os.path.join(projetos, "db_issues.json"), [_issue(1), _issue(2, mod="26/11/2026 09:00:00")])
    _escrever(os.path.join(temporario, "db_usuarios.json"), [{"nome_usuario": "ana", "data_ultimo_login": "10/12/2026 10:00:00"}])
    _escrever(os.path.join(projetos, "db_usuarios.json"), [{"nome_usuario": "jessica", "data_ultimo_login": "14/12/2026 10:00:00"}])
    _escrever(os.path.join(temporario, "db_anotacoes_pdf.json"), [{"id": 1, "tipo": "desenho", "autor": "A", "filepath": "x.pdf", "data": "01/12/2026 10:00:00"}])
    _escrever(os.path.join(projetos, "db_anotacoes_pdf.json"), [{"id": 1, "tipo": "desenho", "autor": "B", "filepath": "y.pdf", "data": "03/12/2026 10:00:00"}])
    _escrever(os.path.join(temporario, "db_clashes.json"), {"revisoes": []})
    _escrever(os.path.join(projetos, "db_clashes.json"), {"revisoes": []})
    _escrever(os.path.join(projetos, "config.json"), {"pasta_selos": "X:\\selos"})
    _escrever(os.path.join(temporario, "backups", "db_issues_20261020_160115.json"), [])
    _escrever(os.path.join(projetos, "backups", "db_usuarios_20261215_140018.json"), [])
    _escrever(os.path.join(projetos, "backups", "db_usuarios_20261216_024014.json"), [{"nome_usuario": "fulano"}])
    destino = os.path.join(raiz, "Dados", "Vizzo")
    return [("temporario", temporario), ("projetos", projetos)], destino


def test_migrar_une_os_dois_bancos_sem_perder_nada(dois_bancos):
    origens, destino = dois_bancos
    resumo = migracao.migrar(origens, destino, "2.1.0", agora=AGORA)
    saida = os.path.join(destino, "saida")
    issues = _ler(os.path.join(saida, "db_issues.json"))
    assert [i["id"] for i in issues] == [1, 2, 3]
    assert issues[1]["data_modificacao"] == "10/12/2026 09:00:00"  # versão mais nova da issue 2
    assert {u["nome_usuario"] for u in _ler(os.path.join(saida, "db_usuarios.json"))} == {"ana", "jessica"}
    anotacoes = _ler(os.path.join(saida, "db_anotacoes_pdf.json"))
    assert sorted((a["id"], a["autor"]) for a in anotacoes) == [(1, "A"), (2, "B")]  # colisão renumerada
    assert _ler(os.path.join(saida, "db_clashes.json")) == {"revisoes": []}
    assert resumo.relatorios["db_issues.json"].por_origem == {"temporario": 1, "projetos": 0}


def test_migrar_guarda_originais_e_backups_sem_os_backups_de_teste(dois_bancos):
    origens, destino = dois_bancos
    resumo = migracao.migrar(origens, destino, "2.1.0", agora=AGORA)
    guarda = os.path.join(destino, "saida", "backups", "migracao_20261217_120000")
    assert _ler(os.path.join(guarda, "temporario", "db_issues.json"))[2]["id"] == 3
    assert os.path.isfile(os.path.join(guarda, "projetos", "db_usuarios.json"))
    assert os.path.isfile(os.path.join(guarda, "temporario", "backups", "db_issues_20261020_160115.json"))
    assert os.path.isfile(os.path.join(guarda, "projetos", "backups", "db_usuarios_20261215_140018.json"))
    assert not os.path.exists(os.path.join(guarda, "projetos", "backups", "db_usuarios_20261216_024014.json"))
    assert len(resumo.ignorados) == 1


def test_migrar_congela_as_pastas_antigas_e_deixa_um_arquivo_de_bloqueio(dois_bancos):
    origens, destino = dois_bancos
    migracao.migrar(origens, destino, "2.1.0", agora=AGORA)
    for _nome, pasta in origens:
        assert os.path.isfile(pasta)  # o nome da pasta agora é um arquivo de aviso
        with open(pasta, encoding="utf-8") as f:
            assert destino in f.read()
        congelada = pasta + "_MIGRADO_20261217_120000"
        assert os.path.isfile(os.path.join(congelada, "db_issues.json"))  # nada apagado


def test_executavel_antigo_nao_consegue_recriar_a_pasta_bloqueada(dois_bancos):
    """A versão de outubro faz os.makedirs(DB_DIR, exist_ok=True) antes de gravar."""
    origens, destino = dois_bancos
    migracao.migrar(origens, destino, "2.1.0", agora=AGORA)
    pasta_antiga = origens[0][1]
    with pytest.raises(OSError):
        os.makedirs(pasta_antiga, exist_ok=True)
    with pytest.raises(OSError):
        open(os.path.join(pasta_antiga, "db_issues.json"), "w").close()


def test_migrar_grava_config_e_versao_minima(dois_bancos):
    origens, destino = dois_bancos
    migracao.migrar(origens, destino, "2.1.0", agora=AGORA)
    config = _ler(os.path.join(destino, "entrada", "config.json"))
    assert config == {"pasta_selos": "X:\\selos", "versao_minima": "2.1.0"}
    assert os.path.isfile(os.path.join(destino, migracao.LEIA_ME))


def test_migrar_recusa_destino_com_banco_sem_mexer_em_nada(dois_bancos):
    origens, destino = dois_bancos
    _escrever(os.path.join(destino, "saida", "db_issues.json"), [{"id": 99}])
    with pytest.raises(migracao.ErroMigracao):
        migracao.migrar(origens, destino, "2.1.0", agora=AGORA)
    assert all(os.path.isdir(p) for _n, p in origens)
    assert _ler(os.path.join(destino, "saida", "db_issues.json")) == [{"id": 99}]


def test_migrar_recusa_sem_nenhum_banco():
    with pytest.raises(migracao.ErroMigracao):
        migracao.migrar([("a", tempfile.mkdtemp())], os.path.join(tempfile.mkdtemp(), "Vizzo"), "2.1.0")


def test_pasta_em_uso_nao_congela_e_desfaz_as_anteriores(dois_bancos):
    origens, destino = dois_bancos
    rename_real = os.rename

    def rename_que_falha_na_segunda(origem, destino_):
        if origem == origens[1][1]:
            raise PermissionError("arquivo em uso")
        return rename_real(origem, destino_)

    with mock.patch.object(migracao.os, "rename", side_effect=rename_que_falha_na_segunda):
        with pytest.raises(migracao.ErroMigracao, match="Nada foi alterado"):
            migracao.migrar(origens, destino, "2.1.0", agora=AGORA)
    assert all(os.path.isdir(p) for _n, p in origens)
    assert not os.path.exists(destino)


def test_falha_no_meio_desfaz_tudo(dois_bancos):
    origens, destino = dois_bancos
    with mock.patch.object(migracao, "_gravar_json", side_effect=OSError("disco cheio")):
        with pytest.raises(migracao.ErroMigracao, match="desfeita"):
            migracao.migrar(origens, destino, "2.1.0", agora=AGORA)
    assert all(os.path.isdir(p) for _n, p in origens)
    assert _ler(os.path.join(origens[0][1], "db_issues.json"))[2]["id"] == 3
    assert not os.path.exists(destino)


def test_exigir_versao_mantem_as_outras_chaves():
    pasta = tempfile.mkdtemp()
    _escrever(os.path.join(pasta, "entrada", "config.json"), {"pasta_selos": "S"})
    migracao.exigir_versao(pasta, "2.2.0")
    assert _ler(os.path.join(pasta, "entrada", "config.json")) == {"pasta_selos": "S", "versao_minima": "2.2.0"}


def test_exigir_versao_recusa_texto_invalido():
    with pytest.raises(ValueError):
        migracao.exigir_versao(tempfile.mkdtemp(), "dois")


def test_atualizar_testes_copia_producao_para_testes(dois_bancos):
    origens, producao = dois_bancos
    migracao.migrar(origens, producao, "2.1.0", agora=AGORA)
    testes = os.path.join(tempfile.mkdtemp(), "Vizzo_Testes")
    _escrever(os.path.join(testes, "saida", "db_issues.json"), [{"id": 7}])
    migracao.atualizar_testes(producao, testes)
    assert [i["id"] for i in _ler(os.path.join(testes, "saida", "db_issues.json"))] == [1, 2, 3]
    assert _ler(os.path.join(testes, "entrada", "config.json"))["versao_minima"] == "2.1.0"


def test_atualizar_testes_recusa_mesma_pasta():
    pasta = tempfile.mkdtemp()
    with pytest.raises(migracao.ErroMigracao):
        migracao.atualizar_testes(pasta, pasta)


def test_linha_de_comando_migra_com_origens_e_destino(dois_bancos, capsys):
    origens, destino = dois_bancos
    argv = ["migrar", "2.1.0", "--sim", "--destino", destino]
    for _n, pasta in origens:
        argv += ["--origem", pasta]
    assert migracao.main(argv) == 0
    assert "bloqueio criado" in capsys.readouterr().out
    assert os.path.isfile(os.path.join(destino, "saida", "db_issues.json"))
