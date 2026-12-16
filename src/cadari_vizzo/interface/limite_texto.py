"""Limite de caracteres numa caixa de texto (tk.Text), com contador "n/limite".

Usado nas caixas de comentário, com o limite do contrato de dados
(`dados.contrato.LIMITE_COMENTARIO`).
"""
import tkinter as tk

from cadari_vizzo.interface.tema import TEMA

# Teclas que não inserem texto: passam mesmo com a caixa cheia.
_TECLAS_LIVRES = {"BackSpace", "Delete", "Left", "Right", "Up", "Down", "Home", "End", "Prior", "Next",
                  "Tab", "Escape", "Return", "KP_Enter", "Shift_L", "Shift_R", "Control_L", "Control_R",
                  "Alt_L", "Alt_R"}


def limitar_texto(caixa: tk.Text, limite: int, contador: tk.Label = None):
    """Impede que `caixa` passe de `limite` caracteres (digitando ou colando)
    e mostra "n/limite" em `contador`, em vermelho quando chega ao limite.
    Devolve a função que reconfere o conteúdo (útil depois de limpar a caixa)."""

    def conferir(_evento=None):
        if not caixa.winfo_exists():
            return
        conteudo = caixa.get("1.0", "end-1c")
        if len(conteudo) > limite:
            caixa.delete(f"1.0+{limite}c", "end")
            conteudo = conteudo[:limite]
        if contador is not None and contador.winfo_exists():
            n = len(conteudo)
            contador.config(text=f"{n}/{limite}", fg=TEMA["critico"] if n >= limite else TEMA["texto_fraco"])

    def ao_teclar(evento):
        cheia = len(caixa.get("1.0", "end-1c")) >= limite
        com_selecao = bool(caixa.tag_ranges("sel"))
        atalho = evento.state & 0x4  # Ctrl: copiar, desfazer etc.
        if cheia and not com_selecao and not atalho and evento.keysym not in _TECLAS_LIVRES and evento.char:
            return "break"
        return None

    caixa.bind("<KeyPress>", ao_teclar, add="+")
    caixa.bind("<KeyRelease>", conferir, add="+")
    caixa.bind("<<Paste>>", lambda e: caixa.after_idle(conferir), add="+")
    conferir()
    return conferir
