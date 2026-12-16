"""Ponto de entrada do Cadari Vizzo.

    python -m cadari_vizzo     (a partir do código, com src no PYTHONPATH)
    CadariVizzo.exe            (executável gerado por scripts\\gerar_executavel.bat)
"""
import logging
import sys

from cadari_vizzo import __version__
from cadari_vizzo.config import NOME_AMBIENTE, PASTA_DADOS, configurar_log
from cadari_vizzo.instancia_unica import garantir_instancia_unica


def main(instancia_unica: bool = True) -> int:
    """Configura o log, garante uma janela só (se `instancia_unica`) e abre o
    app. Devolve o código de saída."""
    arquivo_log = configurar_log()
    logging.info("Cadari Vizzo %s iniciado. Ambiente: %s. Dados: %s. Log: %s",
                 __version__, NOME_AMBIENTE, PASTA_DADOS, arquivo_log)
    if instancia_unica and not garantir_instancia_unica():
        return 0

    from cadari_vizzo.interface.app import AppCDE

    app = AppCDE()
    if app.usuario_atual is not None:
        app.mainloop()
    else:
        app.destroy()  # login cancelado/fechado: encerra sem abrir a janela principal
    return 0


if __name__ == "__main__":
    sys.exit(main())
