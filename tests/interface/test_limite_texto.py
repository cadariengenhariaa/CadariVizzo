"""Testes de interface/limite_texto.py: caixa de comentário com até 500 caracteres."""
import tkinter as tk

from cadari_vizzo.dados.contrato import LIMITE_COMENTARIO
from cadari_vizzo.interface.limite_texto import limitar_texto


def test_corta_o_excesso_e_mostra_o_contador():
    raiz = tk.Tk()
    try:
        caixa = tk.Text(raiz)
        contador = tk.Label(raiz)
        conferir = limitar_texto(caixa, LIMITE_COMENTARIO, contador)
        assert contador.cget("text") == f"0/{LIMITE_COMENTARIO}"
        caixa.insert("1.0", "x" * (LIMITE_COMENTARIO + 30))  # como um colar
        conferir()
        assert len(caixa.get("1.0", "end-1c")) == LIMITE_COMENTARIO
        assert contador.cget("text") == f"{LIMITE_COMENTARIO}/{LIMITE_COMENTARIO}"
    finally:
        raiz.destroy()
