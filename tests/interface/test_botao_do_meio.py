"""[9] Botão do meio (clique na rodinha) no visualizador de PDF: o clique
volta para Selecionar, como o Esc; o arraste move a prancha sem trocar a
ferramenta."""
from types import SimpleNamespace

from tests.interface.test_abas_automaticas import _abrir_prancha


def _evento(x, y):
    return SimpleNamespace(x=x, y=y)


def _clique_meio(tela, x=300, y=200):
    tela._meio_pressionado(_evento(x, y))
    tela._meio_solto(_evento(x, y))


def test_eventos_do_botao_do_meio_estao_ligados_ao_canvas():
    a, tela, _ = _abrir_prancha()
    try:
        ligados = tela.canvas.bind()
        # o Tk grava <ButtonPress-2> com o nome <Button-2>
        for evento in ("<Button-2>", "<B2-Motion>", "<ButtonRelease-2>"):
            assert evento in ligados, evento
    finally:
        a.destroy()


def test_clique_do_meio_volta_para_selecionar_de_qualquer_ferramenta():
    a, tela, _ = _abrir_prancha()
    try:
        for ferramenta in ("pin", "measure", "desenho", "forma", "balao", "texto", "edicao"):
            tela.set_tool(ferramenta)
            _clique_meio(tela)
            assert tela.current_tool == "pan", ferramenta
            assert str(tela.canvas.cget("cursor")) == "fleur"
    finally:
        a.destroy()


def test_clique_do_meio_cancela_comentario_com_local_marcado():
    a, tela, _ = _abrir_prancha()
    try:
        tela.set_tool("pin")
        tela.local_pendente = (0, 120.0, 80.0)
        _clique_meio(tela)
        assert tela.current_tool == "pan"
        assert tela.local_pendente is None
    finally:
        a.destroy()


def test_tremida_pequena_ainda_conta_como_clique():
    a, tela, _ = _abrir_prancha()
    try:
        tela.set_tool("desenho")
        tela._meio_pressionado(_evento(300, 200))
        tela._meio_arrastado(_evento(302, 201))
        tela._meio_solto(_evento(302, 201))
        assert tela.current_tool == "pan"
    finally:
        a.destroy()


def test_arrastar_com_o_meio_move_a_prancha_e_mantem_a_ferramenta():
    a, tela, _ = _abrir_prancha()
    try:
        tela._ajustar_zoom(4.0)
        a.update()
        tela.set_tool("pin")
        antes = (tela.canvas.xview()[0], tela.canvas.yview()[0])
        cursor = str(tela.canvas.cget("cursor"))
        tela._meio_pressionado(_evento(400, 300))
        tela._meio_arrastado(_evento(300, 220))
        assert str(tela.canvas.cget("cursor")) == "fleur"
        tela._meio_arrastado(_evento(200, 150))
        tela._meio_solto(_evento(200, 150))
        a.update()
        depois = (tela.canvas.xview()[0], tela.canvas.yview()[0])
        assert tela.current_tool == "pin"
        assert str(tela.canvas.cget("cursor")) == cursor
        assert depois != antes
    finally:
        a.destroy()


def test_quadro_de_atalhos_mostra_o_botao_do_meio():
    a, tela, _ = _abrir_prancha()
    try:
        textos = [d for _col in tela._secoes_atalhos() for _t, itens in _col for _k, d in itens]
        assert "Voltar para Selecionar" in textos
        assert any("Mover a prancha" in t for t in textos)
    finally:
        a.destroy()
