"""Ponto de entrada de DIAGNÓSTICO: igual ao `__main__`, mas com a pasta de
dados isolada num diretório temporário (nunca toca no banco de produção).

É empacotado com console=True (scripts\\CadariVizzo_diagnostico.spec) para
mostrar erros do PyInstaller/VTK que não aparecem numa build sem console.
Não verifica instância única, para abrir junto com o app normal.
Não distribuir.
"""
import os
import sys
import tempfile

# Precisa vir antes de importar cadari_vizzo.config, que lê a variável.
os.environ["CADARI_VIZZO_PASTA_DADOS"] = os.path.join(tempfile.gettempdir(), "cadari_debug_fixo")
os.makedirs(os.path.join(os.environ["CADARI_VIZZO_PASTA_DADOS"], "entrada"), exist_ok=True)
os.makedirs(os.path.join(os.environ["CADARI_VIZZO_PASTA_DADOS"], "saida"), exist_ok=True)

from cadari_vizzo.__main__ import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(instancia_unica=False))
