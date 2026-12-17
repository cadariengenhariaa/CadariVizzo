"""Painel do visualizador de PDF abre a seção certa conforme a ação: quem
escolhe Comentar vai escrever (Problemas); quem clica num pino vai ler
(Comentários). Sem troca manual."""
import os

import fitz

import tkinter as tk
from cadari_vizzo import config
from tests.interface.test_telas_novas import ADMIN, _preparar


def _abrir_prancha():
    pdf = os.path.join(config.DB_DIR, "prancha_abas.pdf")
    doc = fitz.open()
    doc.new_page(width=842, height=595).insert_text((100, 100), "PLANTA")
    doc.save(pdf)
    doc.close()
    a = _preparar(ADMIN)
    tk.Toplevel.wait_window = lambda self, *x, **k: None
    a.sessao.update({"obra": "CA-1000", "disciplina": "PCI", "atribuido_para": "Bruno Projetista"})
    tela = a.abrir_tela_visualizador_pdf()
    tela.reabrir_arquivo(pdf, 0)
    a.update()
    tela.set_tool("pin")
    tela.local_pendente = (0, 200.0, 150.0)
    issue_id = tela.criar_issue_no_local("Verificar cota", "Documentação")
    tela.set_tool("pan")
    return a, tela, issue_id


def test_escolher_comentar_abre_problemas_e_clicar_no_pino_abre_comentarios():
    a, tela, issue_id = _abrir_prancha()
    painel = tela.painel
    try:
        painel.abrir_secao("comentarios")
        tela.set_tool("pin")  # botão Comentar ou tecla C
        assert (painel.aba, painel.secao_aberta) == ("comentarios", "problemas")

        painel.mostrar_aba("certificacao")
        tela.set_tool("pin")
        assert (painel.aba, painel.secao_aberta) == ("comentarios", "problemas")

        tela.selecionar_issue(issue_id)  # clique no pino
        assert painel.secao_aberta == "comentarios"

        tela.ocultar_painel()
        tela.set_tool("pin")
        assert tela.painel_visivel and painel.secao_aberta == "problemas"
    finally:
        a.destroy()


def test_rascunho_da_descricao_sobrevive_a_troca_de_secao():
    a, tela, issue_id = _abrir_prancha()
    painel = tela.painel
    try:
        tela.set_tool("pin")
        painel._tirar_placeholder()
        painel.txt_novo.insert("1.0", "rascunho em andamento")
        tela.selecionar_issue(issue_id)
        tela.set_tool("pin")
        assert painel.txt_novo.get("1.0", "end-1c") == "rascunho em andamento"
    finally:
        a.destroy()
