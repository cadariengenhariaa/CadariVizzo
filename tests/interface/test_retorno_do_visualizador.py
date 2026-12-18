"""[11] O "Voltar" do visualizador leva para a tela de onde o documento foi
aberto: quem abriu pela Verificação (VRF) volta para a VRF, e não para
Meus projetos."""
import os

import fitz
import pytest

import tkinter as tk
from cadari_vizzo import config
from cadari_vizzo.interface.componentes import Icone
from cadari_vizzo.interface.pdf_viewer import PDFViewerFrame
from cadari_vizzo.interface.tela_verificacao import TelaVerificacao
from tests.interface.test_telas_novas import ADMIN, _preparar


def _pdf():
    caminho = os.path.join(config.DB_DIR, "prancha_retorno.pdf")
    doc = fitz.open()
    doc.new_page(width=842, height=595).insert_text((100, 100), "PLANTA")
    doc.save(caminho)
    doc.close()
    return caminho


@pytest.fixture
def app():
    a = _preparar(ADMIN)
    tk.Toplevel.wait_window = lambda self, *x, **k: None
    yield a
    a.destroy()


def _abrir_e_voltar(app, abrir_origem):
    abrir_origem()
    app.update()
    origem = (type(app.tela_atual), app.navegacao_ativa)
    app.abrir_documento(_pdf(), "pdf", obra="CA-1000", disciplina="PCI")
    app.update()
    assert isinstance(app.tela_atual, PDFViewerFrame)
    rotulo = app.rotulo_voltar
    app.voltar_do_visualizador()
    app.update()
    return origem, (type(app.tela_atual), app.navegacao_ativa), rotulo


def test_aberto_pela_vrf_volta_para_a_vrf(app):
    origem, depois, rotulo = _abrir_e_voltar(app, lambda: app.abrir_tela_verificacao("pdf", obra="CA-1000"))
    assert depois == origem
    assert depois[0] is TelaVerificacao
    assert rotulo == "Voltar para Verificações"


def test_vrf_reabre_na_obra_do_documento_aberto(app):
    """A VRF volta na obra do último documento aberto (a da sessão), mesmo
    que ele seja de outra obra que a escolhida ao entrar na VRF."""
    app.abrir_tela_verificacao("pdf", obra="CA-1000")
    app.update()
    app.abrir_documento(_pdf(), "pdf", obra="CA-2000", disciplina="PCI")
    app.update()
    app.voltar_do_visualizador()
    app.update()
    assert isinstance(app.tela_atual, TelaVerificacao)
    assert app.tela_atual.cb_obra.get() == "CA-2000"


def test_aberto_por_meus_projetos_volta_para_meus_projetos(app):
    origem, depois, rotulo = _abrir_e_voltar(app, app.abrir_tela_projetos_pdf)
    assert depois == origem
    assert rotulo == "Voltar para Meus projetos"


def test_aberto_pela_consulta_volta_para_a_consulta(app):
    origem, depois, rotulo = _abrir_e_voltar(app, app.abrir_tela_consulta)
    assert depois == origem
    assert rotulo == "Voltar para Consulta"


def test_menu_do_visualizador_usa_o_retorno(app):
    app.abrir_tela_verificacao("pdf")
    app.update()
    tela = app.abrir_documento(_pdf(), "pdf", obra="CA-1000")
    app.update()
    itens = []
    original = tk.Menu.add_command
    tk.Menu.tk_popup = lambda self, *a, **k: None
    try:
        tk.Menu.add_command = lambda self, **k: (itens.append(k), original(self, **k))[1]
        tela._menu_usuario(type("E", (), {"x_root": 400, "y_root": 100})())
    finally:
        tk.Menu.add_command = original
    voltar = [i for i in itens if str(i.get("label", "")).startswith("Voltar para")]
    assert voltar and voltar[0]["label"] == "Voltar para Verificações"
    voltar[0]["command"]()
    app.update()
    assert isinstance(app.tela_atual, TelaVerificacao)


def test_seta_do_cabecalho_volta_para_a_origem(app):
    """A seta no canto do cabeçalho do PDF também volta para a origem."""
    from cadari_vizzo.interface.pdf_viewer import _BotaoCabecalho
    app.abrir_tela_verificacao("pdf")
    app.update()
    tela = app.abrir_documento(_pdf(), "pdf", obra="CA-1000")
    app.update()
    seta = next(w for w in tela.cabecalho.winfo_children()[0].winfo_children() if isinstance(w, _BotaoCabecalho))
    assert seta.icone == Icone.VOLTAR
    seta.comando(None)
    app.update()
    assert isinstance(app.tela_atual, TelaVerificacao)
