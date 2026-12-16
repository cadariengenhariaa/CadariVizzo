"""Migração do banco do Vizzo para a base comum e atualização do ambiente
de Testes a partir da Produção.

    python -m cadari_vizzo.dados.migracao migrar
        Copia o banco de Z:\\Desenvolvimento\\Projetos\\Vizzo\\banco para
        Z:\\Desenvolvimento\\Dados\\Vizzo (saida\\ e entrada\\) e desativa a
        pasta antiga (os arquivos viram .migrado). Feito uma vez, quando a
        versão 2.0.0 for distribuída.

    python -m cadari_vizzo.dados.migracao atualizar-testes
        Copia o banco de Produção para Testes. Nunca no sentido contrário.

As funções recebem as pastas por parâmetro para poderem ser testadas com
pastas temporárias; a linha de comando usa as pastas de `config`.
"""
import argparse
import os
import shutil
import sys
from dataclasses import dataclass, field
from datetime import datetime

from cadari_vizzo.dados.contrato import ARQUIVOS, ARQUIVOS_BANCO

SUFIXO_MIGRADO = ".migrado"
AVISO_MIGRADO = "MIGRADO_PARA.txt"
LEIA_ME = "LEIA-ME.txt"


class ErroMigracao(Exception):
    """A migração não pode ser feita (origem vazia, destino já em uso etc.)."""


@dataclass
class ResumoMigracao:
    """O que foi copiado e para onde."""

    copiados: list = field(default_factory=list)
    desativados: list = field(default_factory=list)


def _texto_leia_me(nome_ambiente):
    return (
        f"Cadari Vizzo - pasta de dados ({nome_ambiente})\r\n"
        "\r\n"
        "entrada\\  o que alimenta o programa: config.json (endereços da rede)\r\n"
        "saida\\    o que o programa produz: db_issues, db_usuarios, db_clashes,\r\n"
        "          db_anotacoes_pdf e backups\\\r\n"
        "\r\n"
        "Não edite os arquivos de saida\\ com o programa aberto.\r\n"
        "Documentação: docs/base_de_dados.md no repositório CadariVizzo.\r\n"
    )


def preparar_pasta(pasta, nome_ambiente):
    """Cria `entrada\\`, `saida\\` e o LEIA-ME.txt de uma pasta de dados."""
    os.makedirs(os.path.join(pasta, "entrada"), exist_ok=True)
    os.makedirs(os.path.join(pasta, "saida"), exist_ok=True)
    with open(os.path.join(pasta, LEIA_ME), "w", encoding="utf-8", newline="") as f:
        f.write(_texto_leia_me(nome_ambiente))


def _arquivos_do_banco(pasta):
    return [n for n in ARQUIVOS_BANCO if os.path.isfile(os.path.join(pasta, n))]


def migrar(origem, destino, desativar_origem=True, agora=None) -> ResumoMigracao:
    """Copia o banco da pasta antiga `origem` (arquivos soltos) para a pasta de
    dados `destino` (entrada\\ e saida\\).

    Recusa se a origem não tiver banco ou se o destino já tiver um banco.
    Com `desativar_origem`, renomeia os arquivos da origem para *.migrado e
    deixa um aviso: um executável antigo não consegue mais entrar e não grava
    na pasta errada (os backups ficam, e o login antigo para com o aviso de
    restaurar backup)."""
    if not os.path.isdir(origem):
        raise ErroMigracao(f"Pasta de origem não encontrada:\n{origem}")
    encontrados = _arquivos_do_banco(origem)
    if not encontrados:
        raise ErroMigracao(f"Nenhum arquivo do banco em:\n{origem}")
    saida = os.path.join(destino, "saida")
    if os.path.isdir(saida) and _arquivos_do_banco(saida):
        raise ErroMigracao(f"O destino já tem um banco:\n{saida}\n\nNada foi copiado.")

    preparar_pasta(destino, "Produção")
    resumo = ResumoMigracao()
    for nome in encontrados:
        shutil.copy2(os.path.join(origem, nome), os.path.join(saida, nome))
        resumo.copiados.append(os.path.join(saida, nome))
    backups = os.path.join(origem, "backups")
    if os.path.isdir(backups):
        shutil.copytree(backups, os.path.join(saida, "backups"), dirs_exist_ok=True)
        resumo.copiados.append(os.path.join(saida, "backups"))
    config_antigo = os.path.join(origem, ARQUIVOS["config"].nome)
    if os.path.isfile(config_antigo):
        destino_config = os.path.join(destino, "entrada", ARQUIVOS["config"].nome)
        shutil.copy2(config_antigo, destino_config)
        resumo.copiados.append(destino_config)

    if desativar_origem:
        for nome in encontrados:
            antigo = os.path.join(origem, nome)
            os.replace(antigo, antigo + SUFIXO_MIGRADO)
            resumo.desativados.append(antigo)
        agora = agora or datetime.now()
        with open(os.path.join(origem, AVISO_MIGRADO), "w", encoding="utf-8", newline="") as f:
            f.write(f"Banco do Cadari Vizzo migrado em {agora:%d/%m/%Y %H:%M} para:\r\n{destino}\r\n"
                    "\r\nUse o Cadari Vizzo 2.0.0 ou mais novo.\r\n")
    return resumo


def atualizar_testes(producao, testes) -> ResumoMigracao:
    """Copia o banco (saida\\) e o config.json (entrada\\) de Produção para
    Testes, substituindo o que houver em Testes. Nunca no sentido contrário."""
    if os.path.normcase(os.path.abspath(producao)) == os.path.normcase(os.path.abspath(testes)):
        raise ErroMigracao("Produção e Testes apontam para a mesma pasta.")
    saida_producao = os.path.join(producao, "saida")
    encontrados = _arquivos_do_banco(saida_producao)
    if not encontrados:
        raise ErroMigracao(f"Nenhum arquivo do banco em:\n{saida_producao}")
    preparar_pasta(testes, "Testes")
    resumo = ResumoMigracao()
    for nome in encontrados:
        destino = os.path.join(testes, "saida", nome)
        shutil.copy2(os.path.join(saida_producao, nome), destino)
        resumo.copiados.append(destino)
    config_producao = os.path.join(producao, "entrada", ARQUIVOS["config"].nome)
    if os.path.isfile(config_producao):
        destino = os.path.join(testes, "entrada", ARQUIVOS["config"].nome)
        shutil.copy2(config_producao, destino)
        resumo.copiados.append(destino)
    return resumo


def main(argv=None) -> int:
    """Linha de comando: `migrar` ou `atualizar-testes`, com as pastas de config."""
    from cadari_vizzo import config

    parser = argparse.ArgumentParser(prog="python -m cadari_vizzo.dados.migracao", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("acao", choices=("migrar", "atualizar-testes"))
    parser.add_argument("--origem", help="Pasta de origem (padrão: a do comando).")
    parser.add_argument("--destino", help="Pasta de destino (padrão: a do comando).")
    parser.add_argument("--sim", action="store_true", help="Não pedir confirmação.")
    args = parser.parse_args(argv)

    producao = config.AMBIENTES["producao"]["pasta_dados"]
    testes = config.AMBIENTES["testes"]["pasta_dados"]
    if args.acao == "migrar":
        origem, destino = args.origem or config.PASTA_DADOS_ANTIGA, args.destino or producao
    else:
        origem, destino = args.origem or producao, args.destino or testes
    print(f"{args.acao}: {origem}\n  ->  {destino}")
    if not args.sim and input("Confirmar? (s/n) ").strip().lower() != "s":
        print("Cancelado. Nada foi alterado.")
        return 1
    try:
        if args.acao == "migrar":
            resumo = migrar(origem, destino)
        else:
            resumo = atualizar_testes(origem, destino)
    except (ErroMigracao, OSError) as erro:
        print(f"ERRO: {erro}")
        return 1
    for caminho in resumo.copiados:
        print(f"  copiado: {caminho}")
    for caminho in resumo.desativados:
        print(f"  desativado: {caminho}{SUFIXO_MIGRADO}")
    print("Pronto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
