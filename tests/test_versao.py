"""Testes de cadari_vizzo.versao e da trava de versão desatualizada ([16])."""
import json
import os
import tempfile
from unittest import mock

import pytest

from cadari_vizzo import config, versao


@pytest.mark.parametrize("texto, esperado", [("2.1.0", (2, 1, 0)), ("v10.0.3", (10, 0, 3)), (" 1.2.3 ", (1, 2, 3))])
def test_interpretar(texto, esperado):
    assert versao.interpretar(texto) == esperado


@pytest.mark.parametrize("texto", ["", "2.1", "2.1.0.1", "dois", None, "2.x.0"])
def test_interpretar_recusa_invalida(texto):
    with pytest.raises(ValueError):
        versao.interpretar(texto)


@pytest.mark.parametrize("atual, minima, bloqueia", [
    ("2.0.0", "2.1.0", True), ("2.1.0", "2.1.0", False), ("2.10.0", "2.9.0", False),
    ("1.9.9", "2.0.0", True), ("3.0.0", "2.5.1", False), ("2.1.0", "", False),
    ("2.1.0", None, False), ("2.1.0", "lixo", False),
])
def test_desatualizada(atual, minima, bloqueia):
    assert versao.desatualizada(atual, minima) is bloqueia


def test_mensagem_mostra_versoes_e_instalador():
    texto = versao.mensagem_desatualizada("2.0.0", "2.1.0", r"Z:\Setup.exe")
    assert "2.0.0" in texto and "2.1.0" in texto and r"Z:\Setup.exe" in texto


def test_versao_minima_e_relida_do_config_json_a_cada_chamada():
    caminho = os.path.join(tempfile.mkdtemp(), "config.json")
    with mock.patch.object(config, "ARQUIVO_CONFIG", caminho):
        assert config.versao_minima() == ""
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump({"versao_minima": "9.9.9"}, f)
        assert config.versao_minima() == "9.9.9"


def _main_com_minima(minima):
    from cadari_vizzo import __main__ as principal

    with mock.patch.object(principal.config, "versao_minima", return_value=minima), \
            mock.patch.object(principal, "configurar_log", return_value="log"), \
            mock.patch("cadari_vizzo.interface.aviso_versao.avisar_desatualizado") as aviso, \
            mock.patch("cadari_vizzo.interface.app.AppCDE") as app:
        app.return_value.usuario_atual = None
        codigo = principal.main(instancia_unica=False)
    return codigo, aviso, app


def test_abertura_bloqueada_quando_a_versao_e_antiga():
    codigo, aviso, app = _main_com_minima("99.0.0")
    assert codigo == 2
    aviso.assert_called_once()
    app.assert_not_called()


def test_abertura_liberada_na_versao_minima_ou_sem_minima():
    from cadari_vizzo import __version__

    for minima in (__version__, "", "texto errado"):
        codigo, aviso, app = _main_com_minima(minima)
        assert codigo == 0
        aviso.assert_not_called()
        app.assert_called_once()
