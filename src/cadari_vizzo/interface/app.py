"""Aplicativo principal: Visualizador Cadari de Projetos.

Tela inicial que dá acesso aos três módulos:
  - Validação de Pranchas (PDF), com marcação de issues e importação BCF;
  - Validação de Modelo (IFC), com visualizador 3D e marcação de issues por elemento;
  - Consulta, para gestão de todos os registros já criados.
"""
import os
import tkinter as tk
import traceback
from datetime import datetime
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from cadari_vizzo.auth import sessao
from cadari_vizzo.interface.dialogos_conta import DialogLogin, DialogTrocarSenha
from cadari_vizzo.interface.painel_usuarios import PainelUsuarios
from cadari_vizzo.auth.usuarios import carregar_usuarios, salvar_usuarios
from cadari_vizzo.config import ICONE_VIZZO_ICO, ICONE_VIZZO_PNG, OBRAS_FILE, PROJETOS_DIR, VERSAO
from cadari_vizzo.interface.tema import MODOS_TEMA, TEMA
from cadari_vizzo.interface.tela_consulta import ConsultaFrame
from cadari_vizzo.dashboard.dados_painel import resumo_projetos
from cadari_vizzo.interface.tela_dashboard import TelaDashboard
from cadari_vizzo.interface.dialogos import DialogSessao
from cadari_vizzo.interface.ifc_viewer import IFCViewerFrame
from cadari_vizzo.interface.pdf_viewer import PDFViewerFrame
from cadari_vizzo import preferencias
from cadari_vizzo.interface.corretor import CORRETOR
from cadari_vizzo.interface.componentes import configurar_estilos_ttk, fonte
from cadari_vizzo.interface.painel_controle import PainelControle, TelaConformidade, TelaEquipe
from cadari_vizzo.interface.shell import BarraLateral, BarraTopo
from cadari_vizzo.interface.tela_inicio import TelaInicio
from cadari_vizzo.interface.tela_projetos import TelaProjetos
from cadari_vizzo.interface.tela_verificacao import TelaVerificacao
from cadari_vizzo.utils import carregar_banco_dados as _carregar_banco_dados
from cadari_vizzo.utils import definir_avisos
from cadari_vizzo.utils import salvar_banco_dados as _salvar_banco_dados

# openpyxl é necessário para ler o cadastro de obras (.xlsm).
# É importado de forma defensiva — se faltar, o app continua a funcionar
# e apenas avisa que a lista de obras ficará vazia.
try:
    from openpyxl import load_workbook
    OPENPYXL_OK = True
except ImportError:
    OPENPYXL_OK = False

# Avisos do núcleo (banco na rede fora do ar) aparecem como caixa de diálogo.
definir_avisos(aviso=messagebox.showwarning, erro=messagebox.showerror)


class AppCDE(tk.Tk):
    def report_callback_exception(self, exc, val, tb):
        """Por padrão, uma exceção dentro de um callback do Tkinter (ex.:
        comando de botão) só vai pro stderr — invisível numa build
        --windowed sem console, o que já deixou uma tela travada em
        branco sem nenhum aviso (ver histórico: regras_clash.yaml faltando
        no pacote do PyInstaller). Mostra numa caixa de erro em vez de
        engolir silenciosamente."""
        detalhes = "".join(traceback.format_exception(exc, val, tb))
        messagebox.showerror(
            "Erro inesperado",
            f"Ocorreu um erro inesperado e a ação não foi concluída:\n\n{val}\n\n"
            f"Detalhes técnicos (envie um print para o suporte):\n{detalhes[-1500:]}",
        )

    def __init__(self):
        super().__init__()
        self.withdraw()  # some até o login terminar — evita o flash de uma janela sem login
        self.title(f"Cadari Vizzo {VERSAO} — Visualizador de Projetos")
        TEMA.definir(preferencias.carregar().get("tema", "claro"))
        self._aplicar_icone()
        self._aplicar_tema()  # já deixa o estilo ttk pronto para os Entry/Combobox do login

        self.usuario_atual = self._restaurar_sessao_salva()
        if self.usuario_atual is None:
            dialogo_login = DialogLogin(self)
            if dialogo_login.usuario is None:
                return  # main.py não chama mainloop() quando usuario_atual continua None
            self.usuario_atual = dialogo_login.usuario
        CORRETOR.carregar_em_segundo_plano()  # dicionário pt pronto antes do 1º comentário

        self.geometry("1200x800")
        self.state('zoomed')
        self.configure(bg=TEMA["pagina"])
        self.deiconify()

        self.obras_lista = []
        self.obras_info = {}  # "CA-1439A" -> {"nome", "cliente", "projetista"} (planilha de obras)
        self.tela_atual = None
        self.sessao = {"nome": self.usuario_atual["nome"], "obra": "", "disciplina": ""}
        # (item da barra lateral, sub-item) — destacado na navegação
        self.navegacao_ativa = ("inicio", None)
        self.barra_lateral_recolhida = False
        # tela cheia: o visualizador de PDF esconde a barra lateral e a
        # superior (tem o próprio cabeçalho, como no protótipo)
        self.tela_cheia = False
        self._reabrir_ultima_tela = self.abrir_tela_home

        self.issues = _carregar_banco_dados()
        self._ids_base = {i.get("id") for i in self.issues}
        self.ultima_sincronizacao = datetime.now()
        self.carregar_obras()
        self._montar_shell()
        self.abrir_tela_home()
        # obra/disciplina/projetista agora são escolhidos ao INICIAR uma
        # verificação (tela "Verificações"), não num pop-up logo após o login

    # ==========================================
    # MOLDURA (barra lateral + barra superior + conteúdo)
    # ==========================================
    def _montar_shell(self):
        self._cache_telas = {}  # a moldura vai ser recriada: telas guardadas morrem junto
        if getattr(self, "raiz_ui", None) is not None:
            self.raiz_ui.destroy()
        self.raiz_ui = tk.Frame(self, bg=TEMA["pagina"])
        self.raiz_ui.pack(fill=tk.BOTH, expand=True)
        self.barra_lateral = BarraLateral(self.raiz_ui, self, recolhida=self.barra_lateral_recolhida)
        self.barra_lateral.pack(side=tk.LEFT, fill=tk.Y, padx=(10, 0), pady=10)
        self._lado_direito = tk.Frame(self.raiz_ui, bg=TEMA["pagina"])
        self._lado_direito.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.barra_topo = BarraTopo(self._lado_direito, self)
        self.barra_topo.pack(side=tk.TOP, fill=tk.X)
        self.main_container = tk.Frame(self._lado_direito, bg=TEMA["pagina"])
        self.main_container.pack(fill=tk.BOTH, expand=True)

    def _atualizar_barras(self, so_lateral=False):
        self.barra_lateral.destroy()
        self.barra_lateral = BarraLateral(self.raiz_ui, self, recolhida=self.barra_lateral_recolhida)
        if not so_lateral:
            self.barra_topo.destroy()
            self.barra_topo = BarraTopo(self._lado_direito, self)
        self._aplicar_tela_cheia()

    def _aplicar_tela_cheia(self):
        if self.tela_cheia:
            self.barra_lateral.pack_forget()
            self.barra_topo.pack_forget()
            return
        if not self.barra_lateral.winfo_manager():
            self.barra_lateral.pack(side=tk.LEFT, fill=tk.Y, padx=(10, 0), pady=10, before=self._lado_direito)
        if not self.barra_topo.winfo_manager():
            self.barra_topo.pack(side=tk.TOP, fill=tk.X, before=self.main_container)

    def _navegar(self, chave, sub=None):
        self.navegacao_ativa = (chave, sub)
        self._atualizar_barras(so_lateral=True)
        barra = getattr(self, "barra_topo", None)
        if barra is not None and barra.winfo_exists():
            barra.definir_pagina(chave, sub)  # nome da página na barra superior

    def alternar_barra_lateral(self):
        self.barra_lateral_recolhida = not self.barra_lateral_recolhida
        self._atualizar_barras(so_lateral=True)

    @staticmethod
    def _restaurar_sessao_salva():
        """Entra direto se houver sessão salva neste computador (o usuário
        não clicou em Sair). Qualquer falha — rede Z: fora, banco
        ilegível — cai para a tela de login normal."""
        try:
            usuarios = carregar_usuarios()
            usuario = sessao.restaurar_sessao(usuarios)
            if usuario is not None:
                salvar_usuarios(usuarios)  # renova o prazo da sessão
            return usuario
        except Exception:
            return None

    def sair(self):
        """Encerra a sessão e volta para a tela de login (trocar de usuário)."""
        if not messagebox.askyesno("Sair", "Encerrar a sessão e voltar para a tela de login?"):
            return
        try:
            usuarios = carregar_usuarios()
            sessao.encerrar_sessao(usuarios)
            salvar_usuarios(usuarios)
        except Exception:
            sessao.apagar_local()  # sem rede: ao menos esquece a sessão neste computador
        self.withdraw()
        dialogo = DialogLogin(self)
        if dialogo.usuario is None:
            self.destroy()
            return
        self.usuario_atual = dialogo.usuario
        self.sessao = {"nome": self.usuario_atual["nome"], "obra": "", "disciplina": ""}
        self.navegacao_ativa = ("inicio", None)
        self._montar_shell()
        self.abrir_tela_home()
        self.deiconify()
        self.state("zoomed")

    # ==========================================
    # SESSÃO DE TRABALHO (obra / disciplina) — nome vem do login
    # ==========================================
    def abrir_dialogo_sessao(self):
        """Pergunta (ou deixa atualizar) obra/disciplina uma vez, para não
        precisar repetir isso em toda issue criada — só 'Atribuído para'
        continua sendo perguntado por issue, já que varia. Não troca de
        tela: se chamado a partir do visualizador de IFC/PDF, o usuário
        continua exatamente onde estava depois de atualizar a sessão."""
        dialogo = DialogSessao(self, lista_obras=self.obras_lista, sessao_atual=self.sessao)
        if dialogo.obra:
            self.sessao = {"nome": self.usuario_atual["nome"], "obra": dialogo.obra,
                           "disciplina": dialogo.disciplina, "atribuido_para": dialogo.atribuido or ""}
            if hasattr(self.tela_atual, "ao_mudar_sessao"):
                self.tela_atual.ao_mudar_sessao()

    def trocar_minha_senha(self):
        """Troca de senha voluntária, acionável a qualquer momento pelo
        próprio usuário logado (botão no cabeçalho da Home)."""
        usuarios = carregar_usuarios()
        usuario = next((u for u in usuarios if u["nome_usuario"] == self.usuario_atual["nome_usuario"]), None)
        if usuario is None:
            messagebox.showerror("Erro", "Não foi possível localizar sua conta no banco de usuários.")
            return
        dialogo = DialogTrocarSenha(self, usuario, obrigatoria=False)
        if dialogo.trocou:
            sessao.criar_sessao(usuario)  # a troca derrubou as sessões; mantém esta conectada
            salvar_usuarios(usuarios)
            self.usuario_atual = usuario
            messagebox.showinfo("OK", "Senha alterada com sucesso.")

    # ==========================================
    # IDENTIDADE VISUAL (ícone da janela/barra de tarefas)
    # ==========================================
    def _aplicar_icone(self):
        """Define o ícone da janela/barra de tarefas como o símbolo do
        Cadari Vizzo. Tenta o .ico (melhor suporte nativo no Windows) e
        cai para o .png via iconphoto se o .ico não estiver disponível."""
        try:
            if os.path.exists(ICONE_VIZZO_ICO):
                self.iconbitmap(default=ICONE_VIZZO_ICO)
                return
        except Exception:
            pass
        try:
            if os.path.exists(ICONE_VIZZO_PNG):
                self._icone_img = ImageTk.PhotoImage(Image.open(ICONE_VIZZO_PNG))
                self.iconphoto(True, self._icone_img)
        except Exception:
            pass

    # ==========================================
    # TEMA VISUAL (modo dia/noite, aplicado globalmente aos widgets ttk)
    # ==========================================
    def alternar_tema(self):
        """Dia <-> noturno (atalho; o menu de tema oferece também o daltônico)."""
        self.definir_tema("claro" if TEMA.esta_escuro() else "escuro")

    def definir_tema(self, modo):
        """Troca o modo (dia / noturno / daltônico) e lembra a escolha
        neste computador. Widgets tk "crus" só pegam a cor no momento em
        que são criados, então a moldura e a tela atual são reconstruídas
        — tentando preservar o que está aberto (modelo IFC carregado, PDF
        aberto, página atual)."""
        if modo == TEMA.modo:
            return
        tela = self.tela_atual
        TEMA.definir(modo)
        preferencias.salvar(tema=TEMA.modo)
        self.configure(bg=TEMA["pagina"])
        self._aplicar_tema()
        self._montar_shell()
        self._reabrir_tela_atual(tela)

    def abrir_menu_tema(self, evento):
        """Menu único de aparência — o mesmo na barra superior e no
        cabeçalho do visualizador de PDF."""
        menu = tk.Menu(self, tearoff=0, font=fonte(10))
        escolha = tk.StringVar(master=menu, value=TEMA.modo)
        for modo, rotulo in MODOS_TEMA.items():
            menu.add_radiobutton(label=rotulo, value=modo, variable=escolha,
                                 command=lambda m=modo: self.definir_tema(m))
        menu._escolha = escolha  # mantém a variável viva enquanto o menu existe
        menu.tk_popup(evento.x_root - 120, evento.y_root + 18)

    def _reabrir_tela_atual(self, tela):
        if isinstance(tela, IFCViewerFrame):
            arquivos = list(tela.arquivos_ifc.keys())
            corte_pct = dict(tela.corte_pct)
            self.abrir_tela_visualizador_ifc()
            for caminho in arquivos:
                self.tela_atual._carregar_ifc(caminho, limpar_existente=False)
            self.tela_atual.corte_pct = corte_pct
            return

        if isinstance(tela, PDFViewerFrame):
            caminho_pdf = tela.current_pdf_path
            pagina = tela.current_page
            zoom = tela.zoom_level
            self.abrir_tela_visualizador_pdf()
            if caminho_pdf:
                self.tela_atual.reabrir_arquivo(caminho_pdf, pagina, zoom)
            return

        # Demais telas não guardam estado importante — reabre a última.
        self._reabrir_ultima_tela()

    def _aplicar_tema(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", background=TEMA["bg"], foreground=TEMA["texto"],
                         fieldbackground=TEMA["surface_alt"], font=TEMA["fonte"])
        style.configure("TFrame", background=TEMA["bg"])
        style.configure("TLabel", background=TEMA["bg"], foreground=TEMA["texto"])

        style.configure("TNotebook", background=TEMA["surface"], borderwidth=0)
        style.configure("TNotebook.Tab", background=TEMA["surface"], foreground=TEMA["texto_fraco"],
                         padding=(14, 9), borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", TEMA["surface_alt"])],
                  foreground=[("selected", TEMA["texto"])])

        style.configure("Treeview", background=TEMA["surface_alt"], fieldbackground=TEMA["surface_alt"],
                         foreground=TEMA["texto"], borderwidth=0, rowheight=26)
        style.configure("Treeview.Heading", background=TEMA["surface"], foreground=TEMA["texto_fraco"],
                         relief="flat", borderwidth=0)
        style.map("Treeview",
                  background=[("selected", TEMA["acento"])],
                  foreground=[("selected", TEMA["acento_texto"])])
        style.map("Treeview.Heading", background=[("active", TEMA["surface"])])

        style.configure("TCombobox", fieldbackground=TEMA["surface_alt"], background=TEMA["surface_alt"],
                         foreground=TEMA["texto"], arrowcolor=TEMA["texto_fraco"])
        style.map("TCombobox", fieldbackground=[("readonly", TEMA["surface_alt"])])
        style.configure("TEntry", fieldbackground=TEMA["surface_alt"], foreground=TEMA["texto"])

        style.configure("TScrollbar", background=TEMA["surface"], troughcolor=TEMA["bg"],
                         bordercolor=TEMA["bg"], arrowcolor=TEMA["texto_fraco"])
        style.configure("TScale", background=TEMA["bg"], troughcolor=TEMA["surface_alt"])
        style.configure("TPanedwindow", background=TEMA["bg"])
        configurar_estilos_ttk(self)

    # ==========================================
    # BANCO DE DADOS (REDE)
    # ==========================================
    def salvar_banco_dados(self):
        """Grava mesclando com o que está na rede (ver utils.mesclar_issues):
        um app aberto há horas não desfaz mais o trabalho dos outros. A
        lista é atualizada no lugar, para quem guardou referência a ela."""
        gravadas = _salvar_banco_dados(self.issues, ids_base=self._ids_base)
        if gravadas is not self.issues:
            self.issues[:] = gravadas
        self._ids_base = {i.get("id") for i in self.issues}

    def sincronizar_banco(self):
        self.issues = _carregar_banco_dados()
        self._ids_base = {i.get("id") for i in self.issues}
        self.ultima_sincronizacao = datetime.now()
        if self.tela_atual is not None and hasattr(self.tela_atual, "sincronizar"):
            self.tela_atual.sincronizar()
        elif self.tela_atual is None:
            self.abrir_tela_home(forcar=True)
        self._atualizar_barras()
        messagebox.showinfo("Sincronização", "Banco de dados atualizado com as modificações da rede.")

    # ==========================================
    # CADASTRO DE OBRAS (Excel)
    # ==========================================
    def carregar_obras(self, silencioso=True):
        """
        Lê a coluna B (a partir de B7) do arquivo OBRAS_FILE e popula self.obras_lista
        com os números de obra (Nº CADARI). O cabeçalho 'N CADARI' em B7 é descartado
        automaticamente. Aceita valores numéricos e textuais; remove duplicatas
        mantendo a ordem.
        """
        self.obras_lista = []

        if not OPENPYXL_OK:
            if not silencioso:
                messagebox.showwarning(
                    "openpyxl ausente",
                    "A biblioteca openpyxl não está instalada.\n"
                    "Sem ela, a lista de obras ficará vazia.\n\nInstale com:  pip install openpyxl"
                )
            return

        if not os.path.exists(OBRAS_FILE):
            if not silencioso:
                messagebox.showwarning(
                    "Cadastro de obras indisponível",
                    f"Não foi possível encontrar:\n{OBRAS_FILE}\n\n"
                    "Verifique a conexão com a rede (unidade Z:)."
                )
            return

        try:
            wb = load_workbook(OBRAS_FILE, data_only=True, read_only=True, keep_vba=True)
            ws = wb.active  # primeira planilha; ajuste se precisar de outra
            vistos = set()
            ordem = []
            info = {}
            for row in ws.iter_rows(min_row=7, min_col=2, max_col=8, values_only=True):
                valor = row[0]
                if valor is None:
                    continue
                txt = str(valor).strip()
                if not txt:
                    continue
                if txt.upper().replace(".", "").replace(" ", "") in ("NCADARI", "N°CADARI", "NºCADARI"):
                    continue
                if txt not in vistos:
                    vistos.add(txt)
                    ordem.append(txt)
                    # colunas: B Nº CADARI, C início, D nome do projeto, E comercial,
                    # F cliente, G desenhista, H projetista
                    limpar = lambda v: (str(v).strip() if v not in (None, "-") else "")  # noqa: E731
                    info[txt] = {"nome": limpar(row[2]), "cliente": limpar(row[4]),
                                 "projetista": limpar(row[6])}
            wb.close()
            self.obras_lista = ordem
            self.obras_info = info
            if not silencioso:
                messagebox.showinfo("Obras", f"{len(self.obras_lista)} obras carregadas do cadastro.")
        except Exception as e:
            if not silencioso:
                messagebox.showerror(
                    "Erro ao ler cadastro de obras",
                    f"Falha ao abrir {OBRAS_FILE}\n\nErro: {e}"
                )

    # ==========================================
    # NAVEGAÇÃO ENTRE TELAS
    # ==========================================
    def limpar_container(self):
        """Tira a tela atual da área de conteúdo. Telas guardadas no cache
        só são escondidas (pack_forget); as demais são destruídas."""
        guardadas = {id(f) for _c, f in self._cache_telas.values()}
        for widget in self.main_container.winfo_children():
            if id(widget) in guardadas:
                if widget.winfo_manager() and hasattr(widget, "ao_esconder"):
                    widget.ao_esconder()  # desfaz o que a tela mudou fora dela (ex.: barra superior)
                widget.pack_forget()
            else:
                widget.destroy()
        self.tela_atual = None
        self._chave_tela = None

    def abrir_tela_home(self, forcar=False):
        """Início não passa por `_abrir_modulo` (tela_atual fica None):
        não tem estado próprio para sincronizar/preservar."""
        if not forcar and self._mesma_tela(("inicio",)):
            return
        if not self._iniciar_navegacao(TelaInicio):
            return
        try:
            self.limpar_container()
            self.tela_cheia = False
            self._aplicar_tela_cheia()
            TelaInicio(self.main_container, self).pack(fill=tk.BOTH, expand=True)
            self._reabrir_ultima_tela = self.abrir_tela_home
            self._navegar("inicio")
            self._chave_tela = ("inicio",)
        finally:
            self._finalizar_navegacao()

    # --- Troca de tela com bloqueio ("Carregando…") ---
    # Enquanto uma tela é montada, a janela inteira fica coberta por um
    # aviso de carregamento e recebe um grab: cliques e teclas não chegam
    # aos menus. Isso impede a reentrada (ex.: duplo clique no menu
    # destruindo a tela que ainda estava sendo aberta -> "bad window path").
    _navegando = False

    def _iniciar_navegacao(self, classe=None):
        """Retorna False se já há uma troca de tela em andamento."""
        if self._navegando:
            return False
        self._navegando = True
        self._mostrar_carregando(classe)
        return True

    _chave_tela = None
    _cache_telas = {}

    # --- Cache de telas ---
    # Depois da 1ª visita, a tela não é destruída ao sair: fica escondida e,
    # na volta, reaparece na hora e só chama `sincronizar()` para atualizar
    # os dados. Uma entrada por classe; se a mesma tela for pedida com
    # outros parâmetros (ex.: Consulta com outra busca), a antiga é trocada.
    # Os visualizadores PDF/IFC ficam fora (pesados e presos a um arquivo).
    def _tela_do_cache(self, classe, chave):
        item = self._cache_telas.get(classe)
        if item is None:
            return None
        chave_guardada, frame = item
        if chave_guardada == chave and frame.winfo_exists():
            return frame
        del self._cache_telas[classe]  # parâmetros mudaram: monta de novo
        if frame.winfo_exists() and frame is not self.tela_atual:
            frame.destroy()
        return None

    def _mostrar_do_cache(self, frame, chave, navegacao):
        self.limpar_container()
        self.tela_cheia = False
        self._aplicar_tela_cheia()
        frame.pack(fill=tk.BOTH, expand=True)
        self.tela_atual = frame
        self._chave_tela = chave
        if hasattr(frame, "ao_mostrar"):
            frame.ao_mostrar()
        if navegacao:
            self._navegar(*navegacao)
        if hasattr(frame, "sincronizar"):
            try:
                frame.sincronizar()  # dados podem ter mudado enquanto estava escondida
            except tk.TclError:
                pass
        frame.focus_set()
        return frame

    def _mesma_tela(self, chave):
        """True se `chave` é a tela já aberta (e ela ainda existe)."""
        if self._chave_tela != chave:
            return False
        filhos = self.main_container.winfo_children()
        return bool(filhos) and all(f.winfo_exists() for f in filhos)

    def _finalizar_navegacao(self):
        self._esconder_carregando()
        self._navegando = False

    _NOMES_TELAS = {
        "TelaProjetos": "Projetos", "PDFViewerFrame": "Validação Pranchas",
        "IFCViewerFrame": "Validação Modelo", "TelaVerificacao": "Verificações",
        "ConsultaFrame": "Consulta", "PainelUsuarios": "Gerenciar Usuários",
        "TelaInicio": "Início",
    }

    def _mostrar_carregando(self, classe=None):
        """Cobre só a área de conteúdo (menu e barra do topo continuam
        visíveis) com um cartão da marca. O grab bloqueia a janela toda."""
        if getattr(self, "_overlay_carregando", None) is not None:
            return
        from cadari_vizzo.interface.componentes import Cartao
        from cadari_vizzo.interface.shell import imagem_marca

        nome = self._NOMES_TELAS.get(getattr(classe, "__name__", ""), "")
        if not nome and classe in (TelaDashboard, PainelControle, TelaConformidade, TelaEquipe):
            nome = "Dashboard"

        overlay = tk.Frame(self, bg=TEMA["pagina"], cursor="watch")
        alvo = self.main_container if self.main_container.winfo_ismapped() else self
        overlay.place(in_=alvo, relx=0, rely=0, relwidth=1, relheight=1)

        cartao = Cartao(overlay, raio=16, padding=(40, 28))
        cartao.place(relx=0.5, rely=0.45, anchor="center")
        corpo = cartao.corpo
        self._img_carregando = imagem_marca(52, overlay)
        tk.Label(corpo, image=self._img_carregando, bg=TEMA["card"]).pack()
        tk.Label(corpo, text=f"Abrindo {nome}" if nome else "Carregando",
                 bg=TEMA["card"], fg=TEMA["titulo"], font=fonte(12, "bold")).pack(pady=(16, 2))
        tk.Label(corpo, text="Só um instante…", bg=TEMA["card"], fg=TEMA["texto_fraco"],
                 font=fonte(9)).pack()
        # barrinha de progresso discreta (estática: o Tk fica ocupado
        # montando a tela, então uma animação ficaria congelada)
        trilho = tk.Frame(corpo, bg=TEMA["campo"], width=160, height=4)
        trilho.pack(pady=(18, 0))
        trilho.pack_propagate(False)
        tk.Frame(trilho, bg=TEMA["acento"], width=64, height=4).place(x=48, y=0)

        overlay.lift()
        self._overlay_carregando = overlay
        try:
            overlay.grab_set()
        except tk.TclError:
            pass  # janela ainda não visível: só o sinalizador já protege
        overlay.update_idletasks()  # pinta o aviso antes do trabalho pesado

    def _esconder_carregando(self):
        overlay = getattr(self, "_overlay_carregando", None)
        self._overlay_carregando = None
        if overlay is None:
            return
        try:
            overlay.grab_release()
            overlay.destroy()
        except tk.TclError:
            pass

    def _abrir_modulo(self, classe_frame, navegacao=None, tela_cheia=False, **kwargs):
        """Troca a tela da área de conteúdo. Retorna a nova tela, ou None se
        já havia uma troca em andamento (clique repetido é ignorado).
        Se a tela pedida já é a que está aberta (mesma classe e mesmos
        parâmetros), não recarrega: só devolve a tela atual."""
        chave = (classe_frame, tela_cheia, tuple(sorted((k, repr(v)) for k, v in kwargs.items())))
        if self._mesma_tela(chave):
            return self.tela_atual
        if self._navegando:
            return None
        guardada = self._tela_do_cache(classe_frame, chave)
        if guardada is not None:
            return self._mostrar_do_cache(guardada, chave, navegacao)
        if not self._iniciar_navegacao(classe_frame):
            return None
        try:
            self.limpar_container()
            self.tela_cheia = tela_cheia
            self._aplicar_tela_cheia()
            frame = classe_frame(self.main_container, self, **kwargs)
            frame.pack(fill=tk.BOTH, expand=True)
            self.tela_atual = frame
            self._chave_tela = chave
            if not tela_cheia:  # visualizadores PDF/IFC (tela cheia) não vão pro cache
                self._cache_telas[classe_frame] = (chave, frame)
            if navegacao:
                self._navegar(*navegacao)
            # Força o Windows a repintar a janela (evita área preta depois de
            # trocar para telas pesadas, como o IFC viewer). Os cliques que
            # chegarem aqui vão para o overlay (grab), não para os menus.
            self.update()
        finally:
            self._finalizar_navegacao()
        if frame.winfo_exists():
            frame.focus_set()
        return frame

    # --- Validação de pranchas (PDF) / modelos (IFC) ---
    def abrir_tela_projetos_pdf(self):
        self._reabrir_ultima_tela = self.abrir_tela_projetos_pdf
        self._abrir_modulo(TelaProjetos, ("pdf",), tipo_doc="pdf")

    def abrir_tela_projetos_ifc(self):
        self._reabrir_ultima_tela = self.abrir_tela_projetos_ifc
        self._abrir_modulo(TelaProjetos, ("ifc",), tipo_doc="ifc")

    def abrir_tela_visualizador_pdf(self, pasta_inicial=None):
        tela = self._abrir_modulo(PDFViewerFrame, ("pdf",), tela_cheia=True)
        if tela and pasta_inicial:
            self.after(100, lambda: tela.open_pdf(initialdir=pasta_inicial))
        return tela

    def abrir_tela_visualizador_ifc(self, pasta_inicial=None):
        tela = self._abrir_modulo(IFCViewerFrame, ("ifc",), tela_cheia=True)
        if tela and pasta_inicial and hasattr(tela, "lbl_modelo"):
            self.after(100, lambda: tela.abrir_ifc(initialdir=pasta_inicial))
        return tela

    def abrir_projeto(self, obra, tipo_doc="pdf"):
        """"Abrir projeto": o projeto já tem caminho — abre DIRETO o último
        documento verificado dele (sem seletor de arquivo). Sem documento
        anterior, vai para "Iniciar verificação" já com a obra escolhida."""
        for resumo in resumo_projetos(self.issues, tipo_doc=tipo_doc):
            if resumo["obra"] == obra and resumo["ultimo_arquivo"] and os.path.exists(resumo["ultimo_arquivo"]):
                disciplina = resumo["disciplinas"][0] if len(resumo["disciplinas"]) == 1 else \
                    self.sessao.get("disciplina", "")
                self.abrir_documento(resumo["ultimo_arquivo"], tipo_doc, obra=obra, disciplina=disciplina)
                return
        self.abrir_tela_verificacao(tipo_doc=tipo_doc, obra=obra)

    def abrir_documento(self, caminho, tipo_doc="pdf", obra=None, disciplina=None, atribuido=None, pagina=0):
        """Abre um documento direto no visualizador, já com a sessão da
        verificação (obra/disciplina/projetista) preenchida."""
        if obra:
            self.sessao["obra"] = obra
        if disciplina:
            self.sessao["disciplina"] = disciplina
        if atribuido is not None:
            self.sessao["atribuido_para"] = atribuido
        if tipo_doc == "ifc":
            tela = self.abrir_tela_visualizador_ifc()
            if hasattr(tela, "_carregar_ifc"):
                def carregar():
                    tela._carregar_ifc(caminho, limpar_existente=True)
                    tela.after(300, tela._resetar_camera)  # garante o 1º quadro (senão fica preto até mexer)
                self.after(50, carregar)
        else:
            tela = self.abrir_tela_visualizador_pdf()
            if tela:
                tela.reabrir_arquivo(caminho, pagina)
        return tela

    def abrir_tela_verificacao(self, tipo_doc="pdf", obra=None):
        self._reabrir_ultima_tela = lambda: self.abrir_tela_verificacao(tipo_doc)
        self._abrir_modulo(TelaVerificacao, ("vrf",), tipo_doc=tipo_doc, obra=obra)

    @staticmethod
    def pasta_da_obra(obra):
        if not obra:
            return None
        pasta = os.path.join(PROJETOS_DIR, obra.strip())
        return pasta if os.path.isdir(pasta) else None


    # --- Consulta / Dashboard / Usuários ---
    def abrir_tela_consulta(self, busca=None, issue_id=None, atribuido=None, obra=None):
        self._reabrir_ultima_tela = self.abrir_tela_consulta
        self._abrir_modulo(ConsultaFrame, ("consulta",), busca=busca, issue_id=issue_id,
                           atribuido=atribuido, obra=obra)

    def abrir_tela_dashboard(self, aba="visao"):
        telas = {"visao": PainelControle, "equipe": TelaEquipe,
                 "conformidade": TelaConformidade, "relatorio": TelaDashboard}
        aba = aba if aba in telas else "visao"
        self._reabrir_ultima_tela = lambda: self.abrir_tela_dashboard(aba)
        self._abrir_modulo(telas[aba], ("dashboard", aba))

    def abrir_tela_usuarios(self):
        self._reabrir_ultima_tela = self.abrir_tela_usuarios
        self._abrir_modulo(PainelUsuarios, ("usuarios",))
