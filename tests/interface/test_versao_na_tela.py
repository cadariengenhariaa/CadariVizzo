"""[16] Versão visível na barra lateral e trava com o app aberto."""
import json
import os
from unittest import mock

from cadari_vizzo import config
from cadari_vizzo.interface import app as app_module
from cadari_vizzo.interface.app import AppCDE

USUARIO = {"nome_usuario": "admin", "email": "a@a.com", "nome": "Ana", "papel": "administrador",
           "setor": "Setor BIM", "ativo": True}


def _abrir_app():
    with open(config.DB_FILE, "w", encoding="utf-8") as f:
        json.dump([], f)
    with open(os.path.join(config.DB_DIR, "db_usuarios.json"), "w", encoding="utf-8") as f:
        json.dump([dict(USUARIO, senha_hash="x", senha_salt="y")], f)

    class _Login:
        def __init__(self, parent):
            self.usuario = USUARIO

    app_module.DialogLogin = _Login
    AppCDE.carregar_obras = lambda self, silencioso=True: setattr(self, "obras_lista", [])
    return AppCDE()


def test_barra_lateral_mostra_a_versao():
    a = _abrir_app()
    try:
        assert config.VERSAO in a.barra_lateral.lbl_versao.cget("text")
        assert config.VERSAO in a.title()
    finally:
        a.destroy()


def test_app_aberto_fecha_quando_passa_a_exigir_versao_nova():
    a = _abrir_app()
    with mock.patch.object(app_module, "versao_minima", return_value="99.0.0"), \
            mock.patch.object(app_module, "avisar_desatualizado") as aviso, \
            mock.patch.object(a, "destroy") as fechar:
        a._conferir_versao()
    try:
        aviso.assert_called_once()
        fechar.assert_called_once()
    finally:
        AppCDE.destroy(a)


def test_app_aberto_segue_na_versao_minima():
    a = _abrir_app()
    try:
        with mock.patch.object(app_module, "versao_minima", return_value=config.VERSAO), \
                mock.patch.object(app_module, "avisar_desatualizado") as aviso:
            a._conferir_versao()
        aviso.assert_not_called()
    finally:
        a.destroy()
