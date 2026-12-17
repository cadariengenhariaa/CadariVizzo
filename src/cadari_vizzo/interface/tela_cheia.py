"""Tela cheia (F11)
O `attributes("-fullscreen")` do Tk no Windows sempre põe a janela no
monitor principal e, para isso, destrói e recria a janela inteira (a tela
"pisca" e tudo é redesenhado). Aqui, no Windows, a tela cheia é feita como
nos navegadores: a moldura e a barra de título são retiradas e a janela é
esticada sobre o monitor em que já está, num único passo; ao sair, a
moldura volta e a janela retoma exatamente a posição e o estado anteriores
(maximizada ou não). Fora do Windows, usa o recurso do próprio Tk."""
import functools
import sys

GWL_STYLE = -16
WS_OVERLAPPEDWINDOW = 0x00CF0000  # barra de título, moldura, botões
SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER = 0x0001, 0x0002, 0x0004
SWP_NOOWNERZORDER, SWP_FRAMECHANGED = 0x0200, 0x0020
MONITOR_DEFAULTTONEAREST = 2


@functools.lru_cache(maxsize=None)
def _estruturas():
    """MONITORINFO e WINDOWPLACEMENT definidos UMA vez: a posição salva ao
    entrar na tela cheia é usada ao sair, e o ctypes recusa uma estrutura
    de outra definição (era o erro do Esc)."""
    import ctypes
    from ctypes import wintypes

    class MONITORINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]

    class WINDOWPLACEMENT(ctypes.Structure):
        _fields_ = [("length", wintypes.UINT), ("flags", wintypes.UINT), ("showCmd", wintypes.UINT),
                    ("ptMinPosition", wintypes.POINT), ("ptMaxPosition", wintypes.POINT),
                    ("rcNormalPosition", wintypes.RECT)]

    return MONITORINFO, WINDOWPLACEMENT


@functools.lru_cache(maxsize=None)
def _user32():
    import ctypes
    from ctypes import wintypes

    MONITORINFO, WINDOWPLACEMENT = _estruturas()
    u = ctypes.windll.user32
    u.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    u.GetWindowLongW.restype = ctypes.c_long
    u.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
    u.SetWindowLongW.restype = ctypes.c_long
    u.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
    u.MonitorFromWindow.restype = wintypes.HMONITOR
    u.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFO)]
    u.GetWindowPlacement.argtypes = [wintypes.HWND, ctypes.POINTER(WINDOWPLACEMENT)]
    u.SetWindowPlacement.argtypes = [wintypes.HWND, ctypes.POINTER(WINDOWPLACEMENT)]
    u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                               ctypes.c_int, wintypes.UINT]
    return u


def esta_em_tela_cheia(janela):
    if sys.platform == "win32":
        return getattr(janela, "_tela_cheia_anterior", None) is not None
    return bool(janela.attributes("-fullscreen"))


def alternar_tela_cheia(janela):
    if sys.platform != "win32":
        janela.attributes("-fullscreen", not janela.attributes("-fullscreen"))
        return
    import ctypes

    MONITORINFO, WINDOWPLACEMENT = _estruturas()
    u = _user32()
    hwnd = int(janela.wm_frame(), 16)  # a janela de verdade do Windows (com a moldura)
    anterior = getattr(janela, "_tela_cheia_anterior", None)
    if anterior is None:  # entrar
        estilo = u.GetWindowLongW(hwnd, GWL_STYLE)
        posicao = WINDOWPLACEMENT()
        posicao.length = ctypes.sizeof(WINDOWPLACEMENT)
        monitor = MONITORINFO()
        monitor.cbSize = ctypes.sizeof(MONITORINFO)
        if not (u.GetWindowPlacement(hwnd, ctypes.byref(posicao)) and
                u.GetMonitorInfoW(u.MonitorFromWindow(hwnd, MONITOR_DEFAULTTONEAREST), ctypes.byref(monitor))):
            return
        janela._tela_cheia_anterior = (estilo, posicao)
        r = monitor.rcMonitor
        u.SetWindowLongW(hwnd, GWL_STYLE, estilo & ~WS_OVERLAPPEDWINDOW)
        u.SetWindowPos(hwnd, None, r.left, r.top, r.right - r.left, r.bottom - r.top,
                       SWP_NOZORDER | SWP_NOOWNERZORDER | SWP_FRAMECHANGED)
    else:  # sair: moldura e posição de antes
        estilo, posicao = anterior
        u.SetWindowLongW(hwnd, GWL_STYLE, estilo)
        u.SetWindowPlacement(hwnd, ctypes.byref(posicao))
        u.SetWindowPos(hwnd, None, 0, 0, 0, 0,
                       SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOOWNERZORDER | SWP_FRAMECHANGED)
        janela._tela_cheia_anterior = None  # só depois de restaurar: se algo falhar, o F11/Esc tenta de novo
