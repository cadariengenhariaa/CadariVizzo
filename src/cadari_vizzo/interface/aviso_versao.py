"""Aviso de Vizzo desatualizado ([16]): explica, oferece abrir a pasta do
instalador e o programa fecha. A regra fica em `cadari_vizzo.versao`."""
import os
import subprocess
import tkinter as tk
from tkinter import messagebox

from cadari_vizzo.versao import mensagem_desatualizada


def abrir_instalador(instalador: str):
    """Abre o Explorer com o instalador selecionado (ou a pasta dele)."""
    if os.path.isfile(instalador):
        subprocess.Popen(["explorer", "/select,", instalador])
    elif os.path.isdir(os.path.dirname(instalador)):
        os.startfile(os.path.dirname(instalador))


def avisar_desatualizado(atual: str, minima: str, instalador: str, parent=None) -> bool:
    """Mostra o aviso. Devolve True se a pessoa pediu para abrir o instalador."""
    raiz = None
    if parent is None:
        raiz = tk.Tk()
        raiz.withdraw()
    try:
        abrir = messagebox.askyesno(
            "Cadari Vizzo desatualizado",
            mensagem_desatualizada(atual, minima, instalador) + "\n\nAbrir a pasta do instalador agora?",
            icon="warning", parent=parent or raiz)
        if abrir:
            abrir_instalador(instalador)
        return abrir
    finally:
        if raiz is not None:
            raiz.destroy()
