"""[12] "Verificar todos" na VRF: abre o visualizador com o lote da pasta e
navega entre os documentos (botões, ] e [, e o menu com a situação)."""
import os

import fitz
import pytest

import tkinter as tk
from cadari_vizzo import config
from cadari_vizzo.interface.pdf_viewer import PDFViewerFrame
from cadari_vizzo.interface.tela_verificacao import TelaVerificacao
from tests.interface.test_telas_novas import ADMIN, _preparar

NOMES = ["1439A-PCI-01_R00.pdf", "1439A-PCI-01_R01.pdf", "1439A-PCI-02_R00.pdf",
         "1439A-PCI-02_R00_HAC_APCR.pdf", "1439A-PCI-03_R00.pdf"]


def _pdf(caminho, texto):
    doc = fitz.open()
    doc.new_page(width=842, height=595).insert_text((100, 100), texto)
    doc.save(caminho)
    doc.close()


@pytest.fixture
def ambiente(monkeypatch):
    base = os.path.join(config.DB_DIR, "projetos")
    pasta = os.path.join(base, "CA-1439A", "1439A-VRF", "1439A-PCI")
    os.makedirs(pasta)
    for nome in NOMES:
        _pdf(os.path.join(pasta, nome), nome)
    monkeypatch.setattr(config, "PROJETOS_DIR", base)
    a = _preparar(ADMIN)
    tk.Toplevel.wait_window = lambda self, *x, **k: None
    a.sessao.update({"obra": "CA-1439A", "disciplina": "PCI"})
    yield a, pasta
    a.destroy()


def _vrf(app):
    app.abrir_tela_verificacao("pdf", obra="CA-1439A")
    app.update()
    tela = app.tela_atual
    assert isinstance(tela, TelaVerificacao)
    return tela


def _lote_esperado(pasta):
    return [os.path.join(pasta, n) for n in ("1439A-PCI-01_R01.pdf", "1439A-PCI-02_R00.pdf", "1439A-PCI-03_R00.pdf")]


def test_vrf_mostra_verificar_todos_e_abre_o_lote(ambiente):
    app, pasta = ambiente
    vrf = _vrf(app)
    assert hasattr(vrf, "btn_verificar_todos")
    vrf.btn_verificar_todos.comando()  # o clique no botão
    app.update()
    tela = app.tela_atual
    assert isinstance(tela, PDFViewerFrame)
    assert tela.lote == _lote_esperado(pasta)
    assert os.path.normcase(tela.current_pdf_path) == os.path.normcase(_lote_esperado(pasta)[0])
    assert tela.nav_lote.winfo_manager()
    assert tela.lbl_lote.cget("text").startswith("Documento 1 de 3")


def _abrir_lote(app, pasta):
    vrf = _vrf(app)
    vrf._verificar_todos([{"caminho": c} for c in _lote_esperado(pasta)])
    app.update()
    return app.tela_atual


def test_navegar_ate_o_ultimo_e_voltar(ambiente):
    app, pasta = ambiente
    tela = _abrir_lote(app, pasta)
    lote = _lote_esperado(pasta)
    assert tela.documento_seguinte()
    assert tela.documento_seguinte()
    assert os.path.normcase(tela.current_pdf_path) == os.path.normcase(lote[2])
    assert tela.lbl_lote.cget("text").startswith("Documento 3 de 3")
    assert not tela.documento_seguinte()          # no último, fica no último
    assert os.path.normcase(tela.current_pdf_path) == os.path.normcase(lote[2])
    assert tela.documento_anterior()
    assert tela.lbl_lote.cget("text").startswith("Documento 2 de 3")
    assert tela.current_page == 0


def test_atalhos_de_teclado_do_lote(ambiente, monkeypatch):
    from cadari_vizzo.interface import pdf_viewer
    mapas = []
    original = pdf_viewer.instalar_atalhos
    monkeypatch.setattr(pdf_viewer, "instalar_atalhos", lambda tela, mapa, **k: (mapas.append(mapa),
                                                                                  original(tela, mapa, **k)))
    app, pasta = ambiente
    tela = _abrir_lote(app, pasta)
    atalhos = dict(tela.ATALHOS_TECLADO)["Navegação"]
    assert any(teclas == ("]",) for teclas, _d in atalhos)
    assert any(teclas == ("[",) for teclas, _d in atalhos)
    mapa = mapas[-1]  # o do visualizador aberto agora (keysym do Tk para ] e [)
    mapa["bracketright"]()
    assert tela.indice_no_lote() == 1
    mapa["bracketleft"]()
    assert tela.indice_no_lote() == 0


def test_menu_do_lote_mostra_situacao_e_abre_o_escolhido(ambiente):
    app, pasta = ambiente
    tela = _abrir_lote(app, pasta)
    lote = _lote_esperado(pasta)
    app.issues.extend([
        {"id": 9001, "filepath": lote[1], "status": "Novo", "page": 0},
        {"id": 9002, "filepath": lote[1], "status": "Fechado", "page": 0},
    ])
    situacao = tela.situacao_do_lote()
    assert [(s[2], s[3]) for s in situacao] == [(0, 0), (1, 2), (0, 0)]
    rotulos, comandos = [], []
    original = tk.Menu.add_command
    tk.Menu.tk_popup = lambda self, *a, **k: None
    try:
        tk.Menu.add_command = lambda self, **k: (rotulos.append(k["label"]), comandos.append(k["command"]),
                                                 original(self, **k))[2]
        tela._menu_lote(type("E", (), {"x_root": 500, "y_root": 80})())
    finally:
        tk.Menu.add_command = original
    assert rotulos[0].startswith("\u25B8 01")
    assert "1 de 2 issues abertas" in rotulos[1]
    assert "sem issues" in rotulos[2]
    comandos[2]()
    assert os.path.normcase(tela.current_pdf_path) == os.path.normcase(lote[2])


def test_abrir_outro_pdf_fora_do_lote_esconde_a_navegacao(ambiente):
    app, pasta = ambiente
    tela = _abrir_lote(app, pasta)
    fora = os.path.join(config.DB_DIR, "fora.pdf")
    _pdf(fora, "FORA")
    tela.reabrir_arquivo(fora)
    app.update()
    assert not tela.nav_lote.winfo_manager()
    tela.reabrir_arquivo(_lote_esperado(pasta)[0])
    app.update()
    assert tela.nav_lote.winfo_manager()


def test_documento_avulso_nao_mostra_navegacao(ambiente):
    app, pasta = ambiente
    vrf = _vrf(app)
    vrf._abrir(os.path.join(pasta, "1439A-PCI-03_R00.pdf"))
    app.update()
    assert app.tela_atual.lote == []
    assert not app.tela_atual.nav_lote.winfo_manager()


def test_lote_sobrevive_a_troca_de_tema(ambiente):
    app, pasta = ambiente
    tela = _abrir_lote(app, pasta)
    tela.documento_seguinte()
    app._reabrir_tela_atual(tela)
    app.update()
    nova = app.tela_atual
    assert nova.lote == _lote_esperado(pasta)
    assert nova.indice_no_lote() == 1
