"""Leitura e gravação seguras dos arquivos JSON do banco na rede
(`config.DB_DIR`): db_issues, db_usuarios, db_clashes e db_anotacoes_pdf.

Três proteções, criadas depois que o banco de usuários foi recriado
vazio (26/11/2026) quando a pasta do banco mudou de lugar:

1. **Pasta inacessível não vira banco novo.** Se `config.DB_DIR` não
   existir ou não estiver acessível (rede Z: fora, pasta movida), nada é
   gravado — `gravar()` levanta `BancoIndisponivel` em vez de criar a
   pasta e um arquivo novo.
2. **Backup antes de gravar.** O arquivo atual é copiado para
   `pasta_backup()` (`<nome>_AAAAMMDD_HHMMSS.json`) antes de cada
   gravação — no máximo um a cada `INTERVALO_BACKUP` por arquivo,
   mantendo os `MAX_BACKUPS` mais recentes.
3. **Gravação atômica.** Escreve num `.tmp` e troca com `os.replace`:
   uma falha no meio nunca deixa o arquivo vazio ou pela metade.

Os caminhos são lidos de `config` em tempo de CHAMADA, para os testes
(que trocam `config.DB_DIR`) nunca tocarem no banco real.
"""
import glob
import json
import os
import random
import shutil
import time
import uuid
from datetime import datetime, timedelta

from cadari_vizzo import config

INTERVALO_BACKUP = timedelta(minutes=10)
MAX_BACKUPS = 50  # por arquivo

# Arquivo ocupado por outro Vizzo: até ~15 s de novas tentativas.
TENTATIVAS = 20
ESPERA_INICIAL = 0.05  # segundos; dobra a cada tentativa
ESPERA_MAXIMA = 1.0


class BancoIndisponivel(Exception):
    """A pasta do banco na rede não está acessível."""


def pasta_backup():
    """Pasta dos backups: `config.BACKUP_DIR` ou, se vazio, `<DB_DIR>\\backups`."""
    return getattr(config, "BACKUP_DIR", None) or os.path.join(config.DB_DIR, "backups")


def banco_acessivel():
    return os.path.isdir(config.DB_DIR)


def garantir_acesso():
    if not banco_acessivel():
        raise BancoIndisponivel(
            "Sem acesso à pasta do banco de dados:\n"
            f"{config.DB_DIR}\n\n"
            "Verifique se a unidade Z: está conectada. Nada foi gravado.")


def _backups_de(caminho):
    base = os.path.splitext(os.path.basename(caminho))[0]
    return sorted(glob.glob(os.path.join(pasta_backup(), f"{base}_*.json")))


def existe_backup(nome_arquivo):
    """True se já houve algum backup desse arquivo — sinal de que ele já
    existiu com dados (então sumir agora é problema, não 1º uso)."""
    return bool(_backups_de(os.path.join(config.DB_DIR, nome_arquivo)))


def fazer_backup(caminho, agora=None):
    """Copia `caminho` para a pasta de backups (se existir e o último
    backup dele for mais antigo que INTERVALO_BACKUP). Devolve o caminho
    do backup criado, ou None."""
    if not os.path.exists(caminho):
        return None
    agora = agora or datetime.now()
    existentes = _backups_de(caminho)
    if existentes:
        ultimo = datetime.fromtimestamp(os.path.getmtime(existentes[-1]))
        if agora - ultimo < INTERVALO_BACKUP:
            return None
    os.makedirs(pasta_backup(), exist_ok=True)
    base = os.path.splitext(os.path.basename(caminho))[0]
    destino = os.path.join(pasta_backup(), f"{base}_{agora:%Y%m%d_%H%M%S}.json")
    _com_tentativas(lambda: shutil.copy2(caminho, destino))
    os.utime(destino)  # mtime = momento do backup (copy2 copia o do original)
    for antigo in _backups_de(caminho)[:-MAX_BACKUPS]:
        try:
            os.remove(antigo)
        except OSError:
            pass
    return destino


def _com_tentativas(acao, tentativas=None, espera=None):
    """Executa `acao()` repetindo enquanto o Windows recusar com
    `PermissionError` (WinError 5/32). Na rede isso acontece quando outro
    Vizzo está com o arquivo aberto no mesmo instante; dura milissegundos.
    Esgotadas as tentativas, a última exceção sobe."""
    tentativas = TENTATIVAS if tentativas is None else tentativas
    espera = ESPERA_INICIAL if espera is None else espera
    for n in range(tentativas):
        try:
            return acao()
        except PermissionError:
            if n == tentativas - 1:
                raise
            time.sleep(min(espera * (2 ** n), ESPERA_MAXIMA) + random.uniform(0, espera))


def ler(caminho, padrao=None):
    """Conteúdo do JSON, ou `padrao` (lista vazia) se o arquivo não existir.
    Lê tudo de uma vez e fecha logo, para segurar o arquivo o mínimo
    possível (um arquivo aberto impede outro Vizzo de trocá-lo)."""
    if not os.path.exists(caminho):
        return [] if padrao is None else padrao

    def _ler():
        with open(caminho, "rb") as f:
            return f.read()
    return json.loads(_com_tentativas(_ler).decode("utf-8"))


def gravar(caminho, dados, indent=4):
    """Grava `dados` com as três proteções descritas no topo do módulo.

    O `.tmp` tem nome único por gravação, para dois usuários salvando ao
    mesmo tempo não disputarem o mesmo arquivo, e a troca tenta de novo
    enquanto outro Vizzo estiver lendo o arquivo."""
    pasta = os.path.dirname(caminho)
    if os.path.normcase(os.path.abspath(pasta)) == os.path.normcase(os.path.abspath(config.DB_DIR)):
        garantir_acesso()
    elif not os.path.isdir(pasta):
        os.makedirs(pasta, exist_ok=True)  # caminho explícito (ex.: testes, CLI)
    fazer_backup(caminho)
    temporario = f"{caminho}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
    try:
        with open(temporario, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=indent)
        _com_tentativas(lambda: os.replace(temporario, caminho))
    except BaseException:
        try:
            os.remove(temporario)
        except OSError:
            pass
        raise
