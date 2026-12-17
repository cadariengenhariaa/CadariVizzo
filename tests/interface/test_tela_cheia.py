"""Tela cheia (F11) no Windows: vai para o monitor em que a janela está e
volta para a posição de antes ao sair (F11 ou Esc).

O Windows é simulado: um `user32` falso com dois monitores (notebook em
x=0 e monitor externo em x=1920) registra o que a tela cheia pede ao
sistema. Assim o teste roda em qualquer máquina, sem mexer em janelas."""
import ctypes

import pytest

from cadari_vizzo.interface import tela_cheia

MONITORES = {1: (0, 0, 1920, 1080), 2: (1920, 0, 4480, 1440)}  # (esquerda, topo, direita, baixo)


class _User32Falso:
    """Dois monitores; a janela está no monitor 2 (externo)."""

    def __init__(self, monitor_da_janela=2):
        self.monitor_da_janela = monitor_da_janela
        self.estilo = 0x16CF0000  # janela comum, com moldura
        self.chamadas = []

    def GetWindowLongW(self, hwnd, indice):
        return self.estilo

    def SetWindowLongW(self, hwnd, indice, estilo):
        self.estilo = estilo
        return 1

    def MonitorFromWindow(self, hwnd, flags):
        return self.monitor_da_janela

    def GetMonitorInfoW(self, monitor, ponteiro):
        info = ponteiro._obj
        info.rcMonitor.left, info.rcMonitor.top, info.rcMonitor.right, info.rcMonitor.bottom = MONITORES[monitor]
        return 1

    def GetWindowPlacement(self, hwnd, ponteiro):
        posicao = ponteiro._obj
        posicao.showCmd = 3  # maximizada
        posicao.rcNormalPosition.left, posicao.rcNormalPosition.top = 2000, 100
        return 1

    def SetWindowPlacement(self, hwnd, ponteiro):
        # o ctypes de verdade recusa uma estrutura de outra definição (o erro do Esc)
        _, WINDOWPLACEMENT = tela_cheia._estruturas()
        if type(ponteiro._obj) is not WINDOWPLACEMENT:
            raise ctypes.ArgumentError("expected LP_WINDOWPLACEMENT instance instead of pointer to WINDOWPLACEMENT")
        self.chamadas.append(("restaurar", ponteiro._obj.showCmd, ponteiro._obj.rcNormalPosition.left))
        return 1

    def SetWindowPos(self, hwnd, depois, x, y, largura, altura, flags):
        self.chamadas.append(("posicionar", x, y, largura, altura))
        return 1


class _JanelaFalsa:
    def wm_frame(self):
        return "0x1234"


@pytest.fixture
def windows(monkeypatch):
    user32 = _User32Falso()
    monkeypatch.setattr(tela_cheia.sys, "platform", "win32")
    monkeypatch.setattr(tela_cheia, "_user32", lambda: user32)
    return user32


def test_f11_ocupa_o_monitor_em_que_a_janela_esta(windows):
    janela = _JanelaFalsa()
    tela_cheia.alternar_tela_cheia(janela)
    assert tela_cheia.esta_em_tela_cheia(janela)
    assert windows.chamadas[-1] == ("posicionar", 1920, 0, 2560, 1440)  # monitor externo, não o do notebook
    assert not windows.estilo & tela_cheia.WS_OVERLAPPEDWINDOW  # sem barra de título nem moldura


def test_sair_restaura_moldura_e_posicao_de_antes(windows):
    janela = _JanelaFalsa()
    tela_cheia.alternar_tela_cheia(janela)
    tela_cheia.alternar_tela_cheia(janela)  # F11 de novo ou Esc
    assert not tela_cheia.esta_em_tela_cheia(janela)
    assert windows.estilo & tela_cheia.WS_OVERLAPPEDWINDOW
    assert ("restaurar", 3, 2000) in windows.chamadas  # maximizada, no monitor externo


def test_entrar_e_sair_varias_vezes(windows):
    janela = _JanelaFalsa()
    for _ in range(3):
        tela_cheia.alternar_tela_cheia(janela)
        assert tela_cheia.esta_em_tela_cheia(janela)
        tela_cheia.alternar_tela_cheia(janela)
        assert not tela_cheia.esta_em_tela_cheia(janela)


def test_se_restaurar_falhar_continua_em_tela_cheia_para_tentar_de_novo(windows, monkeypatch):
    janela = _JanelaFalsa()
    tela_cheia.alternar_tela_cheia(janela)

    def falha(*a):
        raise OSError("falhou")

    monkeypatch.setattr(windows, "SetWindowPlacement", falha)
    with pytest.raises(OSError):
        tela_cheia.alternar_tela_cheia(janela)
    assert tela_cheia.esta_em_tela_cheia(janela)  # o próximo F11/Esc tenta sair de novo
