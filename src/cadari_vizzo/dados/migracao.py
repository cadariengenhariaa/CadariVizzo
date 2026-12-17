"""Migração do banco do Vizzo para a base comum, atualização do ambiente de
Testes e versão mínima exigida.

    python -m cadari_vizzo.dados.migracao migrar
        Une os bancos antigos (Z:\\Temporario\\João Gabriel\\Checklist de
        projetos issues, usado pela versão 1.0 de outubro, e
        Z:\\Desenvolvimento\\Projetos\\Vizzo\\banco, usado da [2] em diante)
        em Z:\\Desenvolvimento\\Dados\\Vizzo e bloqueia as pastas antigas.

    python -m cadari_vizzo.dados.migracao atualizar-testes
        Copia o banco de Produção para Testes. Nunca no sentido contrário.

    python -m cadari_vizzo.dados.migracao exigir-versao 2.1.0
        Grava a versão mínima no entrada\\config.json da Produção: versões
        mais antigas do Vizzo param de abrir e mostram onde está o instalador.

Ordem da migração, pensada para nunca perder dado nem partir o banco de novo:
1. **Congelar:** cada pasta antiga é renomeada para `<nome>_MIGRADO_<data>`.
   Se alguém ainda estiver com o Vizzo aberto, o Windows recusa o rename e
   nada é alterado (as pastas já renomeadas voltam ao nome original).
2. **Unir:** os bancos congelados são unidos (dados/unificacao.py).
3. **Gravar:** o banco unido vai para `saida\\`, os originais e os backups
   vão para `saida\\backups\\migracao_<data>\\<origem>\\`.
4. **Bloquear:** no lugar de cada pasta antiga fica um arquivo com o mesmo
   nome, explicando a mudança. Executáveis antigos não conseguem recriar a
   pasta e não gravam mais no lugar errado.

As funções recebem as pastas por parâmetro para poderem ser testadas com
pastas temporárias; a linha de comando usa as pastas de `config`.
"""
import argparse
import json
import os
import shutil
import sys
from dataclasses import dataclass, field
from datetime import datetime

from cadari_vizzo.dados.contrato import ARQUIVOS, ARQUIVOS_BANCO
from cadari_vizzo.dados.unificacao import UNIR

LEIA_ME = "LEIA-ME.txt"
SUFIXO_CONGELADA = "_MIGRADO_"

# Backups gravados por engano na pasta de produção por testes automáticos
# da versão 1.0 (16/12/2026, dados fictícios). Ficam fora da migração.
BACKUPS_DE_TESTE = frozenset({
    "db_usuarios_20261216_024014.json",
    "db_clashes_20261216_024019.json",
    "db_issues_20261216_024118.json",
    "db_anotacoes_pdf_20261216_024119.json",
})


class ErroMigracao(Exception):
    """A migração não pode ser feita (origem vazia, destino já em uso etc.)."""


@dataclass
class ResumoMigracao:
    """O que foi feito, para mostrar e conferir."""

    copiados: list = field(default_factory=list)
    congeladas: list = field(default_factory=list)   # (pasta original, pasta renomeada)
    bloqueios: list = field(default_factory=list)
    relatorios: dict = field(default_factory=dict)   # arquivo -> RelatorioUniao
    ignorados: list = field(default_factory=list)


def _texto_leia_me(nome_ambiente):
    return (
        f"Cadari Vizzo - pasta de dados ({nome_ambiente})\r\n"
        "\r\n"
        "entrada\\  o que alimenta o programa: config.json (endereços da rede,\r\n"
        "          versão mínima)\r\n"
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


def _ler_json(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _gravar_json(caminho, dados, indent):
    temporario = caminho + ".tmp"
    with open(temporario, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=indent)
    os.replace(temporario, caminho)


def _congelar(origens, agora):
    """Renomeia cada pasta de origem. Se uma falhar, desfaz as anteriores."""
    congeladas = []
    for nome, pasta in origens:
        destino = f"{pasta}{SUFIXO_CONGELADA}{agora:%Y%m%d_%H%M%S}"
        try:
            os.rename(pasta, destino)
        except OSError as erro:
            for original, renomeada in reversed(congeladas):
                os.rename(renomeada, original)
            raise ErroMigracao(
                f"Não foi possível congelar {pasta}:\n{erro}\n\n"
                "Alguém ainda está com o Vizzo aberto. Peça para todos fecharem e rode de novo.\n"
                "Nada foi alterado.") from erro
        congeladas.append((pasta, destino))
    return congeladas


def _texto_bloqueio(destino, agora, versao):
    return (
        f"O banco do Cadari Vizzo foi migrado em {agora:%d/%m/%Y %H:%M} para:\r\n"
        f"{destino}\r\n\r\n"
        f"Esta pasta foi substituída por este aviso para que versões antigas do Vizzo\r\n"
        f"não gravem mais aqui. Instale o Cadari Vizzo {versao} ou mais novo.\r\n"
    )


def migrar(origens, destino, versao_minima, agora=None, indent_banco=None) -> ResumoMigracao:
    """Une os bancos de `origens` ([(nome, pasta)], em ordem de prioridade: o
    primeiro é o mais usado) na pasta de dados `destino` e bloqueia as
    pastas antigas. Grava `versao_minima` no entrada\\config.json.

    Recusa se o destino já tiver banco ou se nenhuma origem tiver banco.
    `indent_banco`: indentação dos JSON gravados (padrão: a do Vizzo)."""
    agora = agora or datetime.now()
    indent_banco = indent_banco or {"db_usuarios.json": 2}
    origens = [(nome, pasta) for nome, pasta in origens if os.path.isdir(pasta)]
    if not any(_arquivos_do_banco(pasta) for _n, pasta in origens):
        raise ErroMigracao("Nenhuma pasta de origem com banco do Vizzo:\n"
                           + "\n".join(p for _n, p in origens))
    saida = os.path.join(destino, "saida")
    if os.path.isdir(saida) and _arquivos_do_banco(saida):
        raise ErroMigracao(f"O destino já tem um banco:\n{saida}\n\nNada foi alterado.")

    resumo = ResumoMigracao()
    resumo.congeladas = _congelar(origens, agora)
    congeladas = [(nome, renomeada) for (nome, _p), (_o, renomeada) in zip(origens, resumo.congeladas)]
    destino_existia = os.path.isdir(destino)
    try:
        _unir_e_gravar(congeladas, destino, versao_minima, agora, indent_banco, resumo)
    except Exception as erro:
        _desfazer(resumo, destino, destino_existia)
        raise ErroMigracao(f"A migração falhou e foi desfeita (as pastas antigas voltaram ao nome "
                           f"original):\n{erro}") from erro

    for original, _renomeada in resumo.congeladas:
        with open(original, "w", encoding="utf-8", newline="") as f:
            f.write(_texto_bloqueio(destino, agora, versao_minima))
        resumo.bloqueios.append(original)
    return resumo


def _desfazer(resumo, destino, destino_existia):
    """Volta as pastas congeladas ao nome original e apaga o que a migração
    criou no destino (só os arquivos dela)."""
    for original, renomeada in reversed(resumo.congeladas):
        if not os.path.exists(original):
            os.rename(renomeada, original)
    if not destino_existia:
        shutil.rmtree(destino, ignore_errors=True)
        return
    for caminho in resumo.copiados:
        if os.path.isdir(caminho):
            shutil.rmtree(caminho, ignore_errors=True)
        elif os.path.isfile(caminho):
            os.remove(caminho)


def _unir_e_gravar(congeladas, destino, versao_minima, agora, indent_banco, resumo):
    """Passos 2 e 3 da migração: unir os bancos e gravar no destino."""
    saida = os.path.join(destino, "saida")
    preparar_pasta(destino, "Produção")
    pasta_migracao = os.path.join(saida, "backups", f"migracao_{agora:%Y%m%d_%H%M%S}")
    for nome_arquivo in ARQUIVOS_BANCO:
        bancos = [(nome, _ler_json(os.path.join(pasta, nome_arquivo)))
                  for nome, pasta in congeladas if os.path.isfile(os.path.join(pasta, nome_arquivo))]
        if not bancos:
            continue
        unido, relatorio = UNIR[nome_arquivo](bancos)
        resumo.relatorios[nome_arquivo] = relatorio
        caminho = os.path.join(saida, nome_arquivo)
        _gravar_json(caminho, unido, indent_banco.get(nome_arquivo, 4))
        resumo.copiados.append(caminho)

    for nome, pasta in congeladas:
        guarda = os.path.join(pasta_migracao, nome)
        os.makedirs(guarda, exist_ok=True)
        for nome_arquivo in _arquivos_do_banco(pasta):
            shutil.copy2(os.path.join(pasta, nome_arquivo), os.path.join(guarda, nome_arquivo))
        backups = os.path.join(pasta, "backups")
        if os.path.isdir(backups):
            for item in os.listdir(backups):
                if item in BACKUPS_DE_TESTE:
                    resumo.ignorados.append(os.path.join(backups, item))
                    continue
                origem_item = os.path.join(backups, item)
                if os.path.isfile(origem_item):
                    os.makedirs(os.path.join(guarda, "backups"), exist_ok=True)
                    shutil.copy2(origem_item, os.path.join(guarda, "backups", item))
        resumo.copiados.append(guarda)

    config_novo = os.path.join(destino, "entrada", ARQUIVOS["config"].nome)
    for _nome, pasta in congeladas:
        config_antigo = os.path.join(pasta, ARQUIVOS["config"].nome)
        if os.path.isfile(config_antigo) and not os.path.isfile(config_novo):
            shutil.copy2(config_antigo, config_novo)
    exigir_versao(destino, versao_minima)


def exigir_versao(pasta_dados, versao):
    """Grava `versao_minima` no entrada\\config.json da pasta de dados,
    mantendo as outras chaves. Versões do Vizzo mais antigas param de abrir."""
    from cadari_vizzo.versao import interpretar
    interpretar(versao)  # recusa texto que não seja X.Y.Z
    caminho = os.path.join(pasta_dados, "entrada", ARQUIVOS["config"].nome)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    dados = _ler_json(caminho) if os.path.isfile(caminho) else {}
    dados["versao_minima"] = versao
    _gravar_json(caminho, dados, 2)
    return caminho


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


def _imprimir_resumo(resumo):
    for original, renomeada in resumo.congeladas:
        print(f"  congelada: {original}\n         ->  {renomeada}")
    for nome, rel in resumo.relatorios.items():
        print(f"  {nome}: {rel.total} itens | só em cada origem: {rel.por_origem} | iguais: {rel.iguais}"
              f" | escolhidos: {len(rel.escolhidos)} | renumerados: {rel.renumerados}")
        for aviso in rel.avisos:
            print(f"    AVISO: {aviso}")
    for caminho in resumo.ignorados:
        print(f"  ignorado (backup de teste): {caminho}")
    for caminho in resumo.bloqueios:
        print(f"  bloqueio criado: {caminho}")


def main(argv=None) -> int:
    """Linha de comando: `migrar`, `atualizar-testes` ou `exigir-versao X.Y.Z`."""
    from cadari_vizzo import __version__, config

    parser = argparse.ArgumentParser(prog="python -m cadari_vizzo.dados.migracao", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("acao", choices=("migrar", "atualizar-testes", "exigir-versao"))
    parser.add_argument("versao", nargs="?", help="Versão mínima (exigir-versao; padrão: a deste código).")
    parser.add_argument("--origem", action="append",
                        help="Pasta de origem; repita para unir várias (padrão: as pastas antigas de config).")
    parser.add_argument("--destino", help="Pasta de destino (padrão: a do comando).")
    parser.add_argument("--sim", action="store_true", help="Não pedir confirmação.")
    args = parser.parse_args(argv)

    producao = config.AMBIENTES["producao"]["pasta_dados"]
    testes = config.AMBIENTES["testes"]["pasta_dados"]
    versao = args.versao or __version__
    if args.acao == "migrar":
        origens = ([(f"origem{n}", p) for n, p in enumerate(args.origem, 1)] if args.origem
                   else list(config.PASTAS_DADOS_ANTIGAS.items()))
        destino = args.destino or producao
        print("migrar (em ordem de prioridade):")
        for nome, pasta in origens:
            print(f"  {nome}: {pasta}")
        print(f"  ->  {destino}  (versão mínima {versao})")
    elif args.acao == "atualizar-testes":
        origem, destino = (args.origem or [producao])[0], args.destino or testes
        print(f"atualizar-testes: {origem}\n  ->  {destino}")
    else:
        destino = args.destino or producao
        print(f"exigir-versao {versao} em {destino}")
    if not args.sim and input("Confirmar? (s/n) ").strip().lower() != "s":
        print("Cancelado. Nada foi alterado.")
        return 1
    try:
        if args.acao == "migrar":
            resumo = migrar(origens, destino, versao)
            _imprimir_resumo(resumo)
        elif args.acao == "atualizar-testes":
            for caminho in atualizar_testes(origem, destino).copiados:
                print(f"  copiado: {caminho}")
        else:
            print(f"  gravado: {exigir_versao(destino, versao)}")
    except (ErroMigracao, OSError, ValueError) as erro:
        print(f"ERRO: {erro}")
        return 1
    print("Pronto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
