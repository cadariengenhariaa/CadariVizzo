"""Gravação e leitura do banco com outro Vizzo usando o mesmo arquivo.

Reproduz o erro de produção de 17/12/2026: "[WinError 5] Acesso negado:
'db_issues.json.tmp' -> 'db_issues.json'", que acontece quando outro
computador está com o arquivo aberto no instante da troca."""
import glob
import json
import multiprocessing
import os
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from cadari_vizzo.dados import banco_json


def _gravador(pasta, n, rodadas, fila):
    """Processo separado: grava `rodadas` vezes o mesmo arquivo."""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
    from cadari_vizzo import config
    config.DB_DIR = pasta
    config.BACKUP_DIR = os.path.join(pasta, "backups")
    from cadari_vizzo.dados import banco_json as bj
    caminho = os.path.join(pasta, "db.json")
    erros = 0
    for r in range(rodadas):
        try:
            bj.gravar(caminho, [{"id": n, "rodada": r, "x": "a" * 20000}])
        except Exception:
            erros += 1
    fila.put(("gravador", erros))


def _leitor(pasta, rodadas, fila):
    """Processo separado: lê o arquivo sem parar."""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
    from cadari_vizzo import config
    config.DB_DIR = pasta
    config.BACKUP_DIR = os.path.join(pasta, "backups")
    from cadari_vizzo.dados import banco_json as bj
    caminho = os.path.join(pasta, "db.json")
    erros = 0
    for _ in range(rodadas):
        try:
            dados = bj.ler(caminho)
            assert isinstance(dados, list) and len(dados) == 1
        except Exception:
            erros += 1
    fila.put(("leitor", erros))


class TestTentativas(unittest.TestCase):
    def test_repete_enquanto_permission_error(self):
        chamadas = []

        def acao():
            chamadas.append(1)
            if len(chamadas) < 3:
                raise PermissionError(5, "Acesso negado")
            return "ok"
        with mock.patch.object(banco_json.time, "sleep"):
            self.assertEqual(banco_json._com_tentativas(acao, tentativas=5), "ok")
        self.assertEqual(len(chamadas), 3)

    def test_desiste_e_repassa_o_erro(self):
        def acao():
            raise PermissionError(5, "Acesso negado")
        with mock.patch.object(banco_json.time, "sleep"):
            with self.assertRaises(PermissionError):
                banco_json._com_tentativas(acao, tentativas=4)

    def test_outros_erros_nao_repetem(self):
        chamadas = []

        def acao():
            chamadas.append(1)
            raise FileNotFoundError("sumiu")
        with self.assertRaises(FileNotFoundError):
            banco_json._com_tentativas(acao, tentativas=5)
        self.assertEqual(len(chamadas), 1)


class TestGravacaoConcorrente(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.caminho = os.path.join(self.pasta, "db.json")
        banco_json.gravar(self.caminho, [{"id": 1}])

    def _tmps(self):
        return glob.glob(os.path.join(self.pasta, "*.tmp"))

    def test_tmp_com_nome_unico_e_sem_sobra(self):
        nomes = []
        original = os.replace

        def espiao(origem, destino):
            nomes.append(origem)
            return original(origem, destino)
        with mock.patch.object(banco_json.os, "replace", espiao):
            banco_json.gravar(self.caminho, [{"id": 2}])
            banco_json.gravar(self.caminho, [{"id": 3}])
        self.assertEqual(len(set(nomes)), 2)
        self.assertNotEqual(nomes[0], self.caminho + ".tmp")
        self.assertEqual(self._tmps(), [])

    def test_falha_definitiva_apaga_o_tmp_e_mantem_o_arquivo(self):
        with mock.patch.object(banco_json.os, "replace",
                               side_effect=PermissionError(5, "Acesso negado")), \
                mock.patch.object(banco_json.time, "sleep"):
            with self.assertRaises(PermissionError):
                banco_json.gravar(self.caminho, [{"id": 99}])
        self.assertEqual(self._tmps(), [])
        self.assertEqual(banco_json.ler(self.caminho), [{"id": 1}])

    @unittest.skipUnless(os.name == "nt", "o bloqueio de arquivo aberto é do Windows")
    def test_grava_quando_outro_programa_solta_o_arquivo(self):
        """Arquivo aberto por outro "Vizzo" por 0,5 s: antes dava WinError 5."""
        f = open(self.caminho, "rb")
        threading.Timer(0.5, f.close).start()
        inicio = time.monotonic()
        banco_json.gravar(self.caminho, [{"id": 42}])
        self.assertGreaterEqual(time.monotonic() - inicio, 0.4)
        self.assertEqual(banco_json.ler(self.caminho), [{"id": 42}])
        self.assertEqual(self._tmps(), [])

    @unittest.skipUnless(os.name == "nt", "o bloqueio de arquivo aberto é do Windows")
    def test_sem_a_correcao_o_erro_de_producao_aparece(self):
        """Confere que o teste acima reproduz o erro de verdade."""
        with open(self.caminho, "rb"):
            with open(self.caminho + ".tmp", "w") as t:
                t.write("[]")
            with self.assertRaises(PermissionError):
                os.replace(self.caminho + ".tmp", self.caminho)
        os.remove(self.caminho + ".tmp")

    def test_varios_processos_gravando_e_lendo(self):
        """4 gravadores e 2 leitores em processos separados, ao mesmo tempo:
        nenhum erro, nenhum .tmp sobrando, arquivo final íntegro."""
        ctx = multiprocessing.get_context("spawn")
        fila = ctx.Queue()
        procs = [ctx.Process(target=_gravador, args=(self.pasta, n, 40, fila)) for n in range(4)]
        procs += [ctx.Process(target=_leitor, args=(self.pasta, 150, fila)) for _ in range(2)]
        for p in procs:
            p.start()
        resultados = [fila.get(timeout=180) for _ in procs]
        for p in procs:
            p.join(timeout=30)
        self.assertEqual([r for r in resultados if r[1]], [], resultados)
        self.assertEqual(self._tmps(), [])
        with open(self.caminho, encoding="utf-8") as f:
            final = json.load(f)
        self.assertEqual(len(final), 1)
        self.assertEqual(final[0]["rodada"], 39)


if __name__ == "__main__":
    unittest.main()
