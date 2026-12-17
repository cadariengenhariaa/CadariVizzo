"""Testes de cadari_vizzo.dados.unificacao: regras de união de bancos."""
from cadari_vizzo.dados import unificacao as u


def _issue(i, criacao="01/12/2026 10:00:00", mod=None, por="Ana", historico=None):
    return {"id": i, "data_criacao": criacao, "criado_por": por, "data_modificacao": mod or criacao,
            "historico": historico or []}


def test_issue_igual_nos_dois_fica_uma_vez():
    lista, rel = u.unir_issues([("t", [_issue(1)]), ("p", [_issue(1)])])
    assert lista == [_issue(1)] and rel.iguais == 1


def test_mesma_issue_editada_fica_a_mais_recente_dos_dois_lados():
    velha, nova = _issue(1, mod="01/12/2026 11:00:00"), _issue(1, mod="05/12/2026 11:00:00")
    assert u.unir_issues([("t", [velha]), ("p", [nova])])[0] == [nova]
    assert u.unir_issues([("t", [nova]), ("p", [velha])])[0] == [nova]


def test_comentario_que_so_existe_no_banco_mais_velho_nao_se_perde():
    c1 = {"data": "02/12/2026 10:00", "texto": "um", "autor": "A"}
    c2 = {"data": "03/12/2026 10:00", "texto": "dois", "autor": "B"}
    nova = _issue(1, mod="05/12/2026 11:00:00", historico=[c2])
    velha = _issue(1, mod="02/12/2026 11:00:00", historico=[c1])
    lista, _ = u.unir_issues([("t", [nova]), ("p", [velha])])
    assert lista[0]["historico"] == [c1, c2]


def test_colisao_de_id_mantem_as_duas_e_renumera_a_de_menor_prioridade():
    a = _issue(5, criacao="01/12/2026 10:00:00", por="Ana")
    b = _issue(5, criacao="03/12/2026 10:00:00", por="Bia")
    lista, rel = u.unir_issues([("t", [a, _issue(9)]), ("p", [b])])
    assert [(i["id"], i["criado_por"]) for i in lista] == [(5, "Ana"), (9, "Ana"), (10, "Bia")]
    assert rel.renumerados == [("p", 5, 10)]


def test_issues_que_so_existem_num_lado_entram_todas():
    lista, rel = u.unir_issues([("t", [_issue(1), _issue(3)]), ("p", [_issue(2)])])
    assert [i["id"] for i in lista] == [1, 2, 3]
    assert rel.por_origem == {"t": 2, "p": 1}


def test_anotacao_movida_depois_fica_a_versao_movida():
    base = {"id": 190, "tipo": "selo", "autor": "A", "filepath": "x.pdf", "data": "26/11/2026 08:36:00", "pontos": [1]}
    movida = dict(base, pontos=[2], movido_em="16/12/2026 15:18:02")
    assert u.unir_anotacoes([("t", [base]), ("p", [movida])])[0] == [movida]


def test_anotacoes_diferentes_com_mesmo_id_ficam_as_duas():
    a = {"id": 191, "tipo": "desenho", "autor": "Nickolas", "filepath": "a.pdf", "data": "26/11/2026 17:00:50"}
    b = {"id": 191, "tipo": "desenho", "autor": "Henrique", "filepath": "b.pdf", "data": "03/12/2026 15:41:10"}
    lista, rel = u.unir_anotacoes([("t", [a, {**a, "id": 241}]), ("p", [b])])
    assert [(x["id"], x["autor"]) for x in lista] == [(191, "Nickolas"), (241, "Nickolas"), (242, "Henrique")]
    assert rel.renumerados == [("p", 191, 242)]


def test_usuario_fica_com_o_cadastro_do_ultimo_login_e_as_sessoes_dos_dois():
    t = {"nome_usuario": "Bruno", "papel": "projetista", "senha_hash": "t", "data_ultimo_login": "25/11/2026 12:24:58",
         "sessoes": [{"hash": "h1", "ultimo_uso": "2026-11-25 12:00:00"}]}
    p = {"nome_usuario": "Bruno", "papel": "administrador", "senha_hash": "p", "data_ultimo_login": "26/11/2026 15:56:50",
         "sessoes": [{"hash": "h2", "ultimo_uso": "2026-11-26 15:00:00"}]}
    lista, rel = u.unir_usuarios([("t", [t]), ("p", [p])])
    assert lista[0]["senha_hash"] == "p" and lista[0]["papel"] == "administrador"
    assert [s["hash"] for s in lista[0]["sessoes"]] == ["h2", "h1"]
    assert rel.escolhidos == [("Bruno", "p", "último login")]


def test_usuario_sem_login_perde_para_quem_tem():
    t = {"nome_usuario": "X", "senha_hash": "t", "data_ultimo_login": None}
    p = {"nome_usuario": "X", "senha_hash": "p", "data_ultimo_login": "01/12/2026 10:00:00"}
    assert u.unir_usuarios([("t", [t]), ("p", [p])])[0][0]["senha_hash"] == "p"


def test_usuarios_de_um_lado_so_entram_todos():
    lista, _ = u.unir_usuarios([("t", [{"nome_usuario": "JoaoGabriel"}]), ("p", [{"nome_usuario": "Jessica"}])])
    assert {x["nome_usuario"] for x in lista} == {"JoaoGabriel", "Jessica"}


def test_clashes_iguais_ficam_um_e_diferentes_avisam():
    dados, rel = u.unir_clashes([("t", {"a": 1}), ("p", {"a": 1})])
    assert dados == {"a": 1} and not rel.avisos
    dados, rel = u.unir_clashes([("t", {"a": 1}), ("p", {"a": 2})])
    assert dados == {"a": 1} and rel.avisos


def test_unir_nao_altera_as_listas_de_entrada():
    t = [_issue(1, mod="05/12/2026 11:00:00", historico=[{"data": "05/12/2026 10:00", "texto": "n"}])]
    p = [_issue(1, mod="01/12/2026 11:00:00", historico=[{"data": "01/12/2026 10:00", "texto": "v"}])]
    copia_t, copia_p = [dict(i) for i in t], [dict(i) for i in p]
    u.unir_issues([("t", t), ("p", p)])
    assert t == copia_t and p == copia_p
