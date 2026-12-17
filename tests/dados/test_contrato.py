"""Testes de cadari_vizzo.dados.contrato: arquivos e limite de comentário."""
import pytest

from cadari_vizzo.dados import contrato


def test_arquivos_do_banco_ficam_em_saida_e_config_em_entrada():
    assert contrato.ARQUIVOS["config"].subpasta == "entrada"
    assert set(contrato.ARQUIVOS_BANCO) == {"db_issues.json", "db_usuarios.json", "db_clashes.json",
                                            "db_anotacoes_pdf.json"}


def test_limites_de_descricao_e_comentario_sao_500():
    assert contrato.LIMITE_DESCRICAO == 500
    assert contrato.LIMITE_COMENTARIO == 500


def test_comentario_no_limite_passa_e_vem_sem_espacos_nas_pontas():
    texto = "a" * 500
    assert contrato.validar_comentario(f"  {texto}  ") == texto


def test_comentario_acima_do_limite_e_recusado():
    with pytest.raises(contrato.ComentarioInvalido):
        contrato.validar_comentario("a" * 501)


def test_comentario_vazio_e_recusado():
    with pytest.raises(contrato.ComentarioInvalido):
        contrato.validar_comentario("   ")


def test_novo_comentario_tem_o_formato_do_historico():
    assert contrato.novo_comentario("ok", "Ana", "16/12/2026 10:00") == {
        "data": "16/12/2026 10:00", "texto": "ok", "autor": "Ana"}
