"""Configuração do Cadari Vizzo: pastas, config.json, recursos, log e
constantes de domínio (status, tipos, disciplinas, setores e selos).

A pasta de dados segue a base comum dos programas internos
(`Z:\\Desenvolvimento\\Dados\\<Programa>`, ver docs/base_de_dados.md):
`entrada\\` guarda o que alimenta o programa (config.json) e `saida\\` o
que ele produz (o banco JSON e os backups). Há dois ambientes, Produção e
Testes; o executável usa Produção e o código-fonte usa Testes, para nunca
gravar na produção por engano. `CADARI_VIZZO_AMBIENTE` troca o ambiente e
`CADARI_VIZZO_PASTA_DADOS` aponta para outra pasta (cópia local, testes).

Endereços da rede ficam no `entrada\\config.json`. Sem ele, valem os
padrões de `_PADROES`, que são os endereços em uso hoje.

O tema visual (paletas e cores) fica em `cadari_vizzo.interface.tema`.
"""
import json
import logging
import os
import sys
from datetime import date

from cadari_vizzo import __version__

VERSAO = __version__
NOME_EXIBICAO = "Cadari Vizzo"

# --- PASTAS DO PROGRAMA ---
# No executável, o PyInstaller descompacta os recursos em sys._MEIPASS.
if getattr(sys, "frozen", False):
    PASTA_BASE = getattr(sys, "_MEIPASS")
    PASTA_APP = os.path.dirname(sys.executable)
else:
    PASTA_BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    PASTA_APP = PASTA_BASE

PASTA_LOGS = os.path.join(PASTA_APP, "logs")


def recurso(*partes: str) -> str:
    """Endereço de um arquivo de `assets/`, no código ou no executável."""
    return os.path.join(PASTA_BASE, "assets", *partes)


def dado(*partes: str) -> str:
    """Endereço de um arquivo de `data/` (dados versionados que o programa lê)."""
    return os.path.join(PASTA_BASE, "data", *partes)


# --- BASE DE DADOS COMUM (Z:\Desenvolvimento\Dados) ---
PASTA_BASE_COMUM = r"Z:\Desenvolvimento\Dados"
AMBIENTES = {
    "producao": {"nome": "Produção", "pasta_dados": os.path.join(PASTA_BASE_COMUM, "Vizzo")},
    "testes": {"nome": "Testes", "pasta_dados": os.path.join(PASTA_BASE_COMUM, "Vizzo_Testes")},
}
# Onde o banco ficava antes da base comum, em ordem de prioridade para a
# migração (dados/migracao.py): a versão de outubro gravava no Temporario e,
# da [2] em diante, em Projetos\Vizzo\banco.
PASTAS_DADOS_ANTIGAS = {
    "temporario": r"Z:\Temporario\João Gabriel\Checklist de projetos issues",
    "projetos": r"Z:\Desenvolvimento\Projetos\Vizzo\banco",
}


def _ambiente() -> str:
    """Ambiente ativo: a variável CADARI_VIZZO_AMBIENTE ou, sem ela, Produção no
    executável e Testes no código-fonte."""
    escolhido = (os.environ.get("CADARI_VIZZO_AMBIENTE") or "").strip().lower()
    if escolhido in AMBIENTES:
        return escolhido
    return "producao" if getattr(sys, "frozen", False) else "testes"


AMBIENTE = _ambiente()
NOME_AMBIENTE = AMBIENTES[AMBIENTE]["nome"]
PASTA_DADOS = os.environ.get("CADARI_VIZZO_PASTA_DADOS") or AMBIENTES[AMBIENTE]["pasta_dados"]
PASTA_ENTRADA = os.path.join(PASTA_DADOS, "entrada")  # o que alimenta o programa
PASTA_SAIDA = os.path.join(PASTA_DADOS, "saida")      # o que o programa produz

# Banco (db_issues, db_usuarios, db_clashes, db_anotacoes_pdf) em saida\.
DB_DIR = PASTA_SAIDA
DB_FILE = os.path.join(DB_DIR, "db_issues.json")
# Cópias de segurança dos arquivos do banco. None = <DB_DIR>\backups, resolvido
# na hora do uso (banco_json.pasta_backup), para acompanhar quem troca DB_DIR.
BACKUP_DIR = None
ARQUIVO_CONFIG = os.path.join(PASTA_ENTRADA, "config.json")

# Valores usados quando o config.json não existe ou não traz a chave.
_PADROES = {
    # cadastro de obras (col B, a partir de B7)
    "arquivo_obras": r"Z:\Publico\RELAÇÃO DE PROJETOS.xlsm",
    # pasta de cada obra: <pasta_projetos>\<Nº Cadari> (ex.: CA-1439A)
    "pasta_projetos": r"Z:\Projetos\Ativos",
    # selos de aprovação (imagens) para carimbar pranchas
    "pasta_selos": r"Z:\Biblioteca\Padronização\Cadari\SELOS",
    # "Ajuda e suporte" (barra lateral) abre o formulário de abertura de chamados
    "executavel_chamados": r"Z:\Biblioteca\Padronização\Cadari\Executaveis\Abertura de Chamados.exe",
    # instalador da versão atual, mostrado quando o Vizzo aberto está desatualizado
    "instalador": r"Z:\Biblioteca\Padronização\Cadari\Cadari Vizzo\CadariVizzo_Setup.exe",
    # versão mínima: versões mais antigas não abrem ([16]); vazio = sem trava
    "versao_minima": "",
    # bootstrap: conta que vira administradora no 1º uso do app
    "email_admin_inicial": "ti@cadariengenharia.com.br",
    "usuario_admin_inicial": "Bruno",
}


def carregar_config(caminho: str = None) -> dict:
    """Lê o config.json da pasta de dados. Sem arquivo (ou ilegível), devolve {}."""
    caminho = caminho or ARQUIVO_CONFIG
    try:
        with open(caminho, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except (OSError, ValueError):
        return {}
    return dados if isinstance(dados, dict) else {}


_CONFIG = {**_PADROES, **{k: v for k, v in carregar_config().items() if v and not k.startswith("_")}}

OBRAS_FILE = _CONFIG["arquivo_obras"]
PROJETOS_DIR = _CONFIG["pasta_projetos"]
SELOS_DIR = _CONFIG["pasta_selos"]
CHAMADOS_EXE = _CONFIG["executavel_chamados"]
EMAIL_ADMIN_INICIAL = _CONFIG["email_admin_inicial"]
NOME_USUARIO_ADMIN_INICIAL = _CONFIG["usuario_admin_inicial"]
INSTALADOR = _CONFIG["instalador"]


def versao_minima() -> str:
    """Versão mínima exigida, relida do config.json a cada chamada (para pegar
    uma exigência nova sem reabrir o programa). Vazio = sem trava."""
    return str(carregar_config().get("versao_minima") or _PADROES["versao_minima"]).strip()

# --- IDENTIDADE VISUAL (em assets/, vai junto no executável) ---
ICONE_VIZZO_PNG = recurso("icone_cadari_vizzo.png")
ICONE_VIZZO_ICO = recurso("icone_cadari_vizzo.ico")
# Tela de login: foto da fachada (imagem "portfólio" do Figma); se faltar,
# cai para a textura listrada da marca.
FUNDO_LOGIN_FOTO = recurso("fundo_login.jpg")
FUNDO_LOGIN_TEXTURA = recurso("fundo_login_textura.jpg")
LOGO_VIZZO_LOGIN = recurso("logo_vizzo_login.png")
LOGO_CADARI_BRANCO = recurso("logo_cadari_branco.png")

# --- ISSUES ---
LISTA_STATUS = ["Novo", "Respondido", "Reaberto", "Fechado"]
LISTA_TIPOS_PDF = ["Concepção", "Documentação", "Dúvida", "Incompatibilidade", "Outro"]
TIPO_PADRAO_PDF = "Documentação"  # causa sugerida ao criar um problema numa prancha
LISTA_TIPOS_IFC = ["Concepção", "Modelagem", "Incompatibilidade", "Dúvida", "Outro"]
LISTA_DISCIPLINAS = ["ADI", "HID", "PCI", "PRE", "CLI", "EXS"]

# Setores da empresa — cadastro de usuários (auth/).
SETOR_BIM = "Setor BIM"  # setor com privilégios de administrador
SETOR_COORDENACAO = "Coordenação de projetos"  # vê o Dashboard de todos, mas não é administrador
LISTA_SETORES = [
    SETOR_BIM, SETOR_COORDENACAO, "Projetista HIS",
    "Projetista PCI", "Projetista HVAC", "Projetista ADI",
]

# --- CERTIFICAÇÃO (selos de aprovação das pranchas) ---
# O nome do arquivo do selo (ex.: "APR.png" em SELOS_DIR) define o status
# da prancha. Descrições ajustáveis aqui; a cor é a do próprio selo.
SELOS_STATUS = {
    "APR": {"descricao": "Aprovado", "cor": "#4A8A12"},
    "APCA": {"descricao": "Aprovado com anotações", "cor": "#C9A51F"},
    "APCR": {"descricao": "Aprovado com ressalvas", "cor": "#D9822B"},
    "RPV": {"descricao": "Reprovado", "cor": "#E2400B"},
}


def configurar_log() -> str:
    """Grava o log em PASTA_LOGS, um arquivo por dia. Devolve o arquivo usado.

    Se a pasta não puder ser criada (sem permissão), o log vai para a pasta
    temporária do usuário.
    """
    pasta = PASTA_LOGS
    try:
        os.makedirs(pasta, exist_ok=True)
    except OSError:
        import tempfile
        pasta = os.path.join(tempfile.gettempdir(), "CadariVizzo", "logs")
        os.makedirs(pasta, exist_ok=True)
    arquivo = os.path.join(pasta, f"{date.today():%Y-%m-%d}.log")
    logging.basicConfig(
        filename=arquivo,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        encoding="utf-8",
    )
    return arquivo
