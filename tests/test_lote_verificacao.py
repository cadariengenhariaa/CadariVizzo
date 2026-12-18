"""[12] Lote de "Verificar todos": quais documentos da pasta VRF entram,
em que ordem, e a situação de cada um (issues e cópia certificada)."""
import os
import tempfile

from cadari_vizzo.projeto_vrf import lote_de_verificacao, situacao_no_lote


def _pasta(*nomes):
    pasta = tempfile.mkdtemp(prefix="teste_lote_")
    for nome in nomes:
        open(os.path.join(pasta, nome), "wb").close()
    os.makedirs(os.path.join(pasta, "1439A-PAST"))
    open(os.path.join(pasta, "1439A-PAST", "antigo_R00.pdf"), "wb").close()
    return pasta


def test_so_originais_ultima_revisao_e_ordem_de_nome():
    pasta = _pasta(
        "PCI-03_R00.pdf",
        "PCI-01_R00.pdf", "PCI-01_R01.pdf",          # duas revisões: fica a R01
        "PCI-02_R00.pdf",
        "PCI-02_R00_HAC_APCR.pdf",                  # cópia certificada: fora do lote
        "memorial.pdf",                             # sem revisão: entra
        "modelo.ifc", "Thumbs.db",
    )
    lote = lote_de_verificacao(pasta, "pdf")
    assert [d["nome"] for d in lote] == ["memorial.pdf", "PCI-01_R01.pdf", "PCI-02_R00.pdf", "PCI-03_R00.pdf"]
    assert [d["copia_certificada"] for d in lote] == [None, None, "APCR", None]


def test_revisao_maior_ganha_mesmo_fora_de_ordem_e_com_caixa_diferente():
    pasta = _pasta("planta_r02.pdf", "planta_R10.pdf", "planta_R09.pdf")
    assert [d["nome"] for d in lote_de_verificacao(pasta)] == ["planta_R10.pdf"]


def test_pasta_vazia_ou_inexistente():
    assert lote_de_verificacao(_pasta()) == []
    assert lote_de_verificacao(None) == []
    assert lote_de_verificacao(r"Z:\nao\existe\mesmo") == []


def test_lote_de_ifc():
    pasta = _pasta("a.ifc", "b.pdf")
    assert [d["nome"] for d in lote_de_verificacao(pasta, "ifc")] == ["a.ifc"]


def test_situacao_conta_issues_abertas_por_documento():
    pasta = _pasta("A_R00.pdf", "B_R00.pdf", "C_R00.pdf")
    lote = lote_de_verificacao(pasta)
    a, b = lote[0]["caminho"], lote[1]["caminho"]
    issues = [
        {"filepath": a, "status": "Novo"},
        {"filepath": a.upper(), "status": "Fechado"},   # mesmo arquivo, caixa diferente
        {"filepath": a, "status": "Respondido"},
        {"filepath": b, "status": "Fechado"},
        {"filepath": "outro.pdf", "status": "Novo"},
        {"status": "Novo"},                              # sem arquivo
    ]
    assert situacao_no_lote(lote, issues) == [
        {"total": 3, "abertas": 2},
        {"total": 1, "abertas": 0},
        {"total": 0, "abertas": 0},
    ]
