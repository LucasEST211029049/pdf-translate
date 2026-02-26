# core/gui.py
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
from core.config import Config
from core.translator import PDFTranslatorService  # Importa o serviço


class PDFTranslatorApp:
    """Classe responsável EXCLUSIVAMENTE por desenhar a tela e captar interações."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Tradutor de PDF Profissional")
        self.root.geometry("600x480")
        self.root.resizable(False, False)

        self.caminho_arquivo = tk.StringVar()
        self.status_texto = tk.StringVar(value="Aguardando ação...")
        self.idioma_origem = tk.StringVar(value="Inglês")
        self.idioma_destino = tk.StringVar(value="Português")

        self._criar_widgets()

    def _criar_widgets(self):
        # Apenas chamadas de criação visual (Código encurtado por brevidade, idêntico ao original)
        lbl_titulo = tk.Label(self.root, text="Tradutor de Documentos PDF", font=("Segoe UI", 18, "bold"), fg="#333")
        lbl_titulo.pack(pady=20)

        # Arquivo
        frame_arquivo = tk.Frame(self.root)
        frame_arquivo.pack(pady=10, padx=20, fill="x")
        tk.Label(frame_arquivo, text="Arquivo PDF:", font=("Segoe UI", 10)).pack(anchor="w")
        tk.Entry(frame_arquivo, textvariable=self.caminho_arquivo, font=("Segoe UI", 10), state="readonly").pack(
            side="left", fill="x", expand=True, padx=(0, 10))
        tk.Button(frame_arquivo, text="Selecionar", command=self.selecionar_arquivo, bg="#e1e1e1").pack(side="right")

        # Idiomas
        frame_idiomas = tk.Frame(self.root)
        frame_idiomas.pack(pady=10, padx=20, fill="x")
        lista_nomes = list(Config.IDIOMAS.keys())

        # Origem
        frame_origem = tk.Frame(frame_idiomas)
        frame_origem.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(frame_origem, text="De (Origem):").pack(anchor="w")
        ttk.Combobox(frame_origem, textvariable=self.idioma_origem, values=lista_nomes, state="readonly").pack(fill="x")

        # Destino
        frame_destino = tk.Frame(frame_idiomas)
        frame_destino.pack(side="left", fill="x", expand=True, padx=(10, 0))
        tk.Label(frame_destino, text="Para (Destino):").pack(anchor="w")
        ttk.Combobox(frame_destino, textvariable=self.idioma_destino, values=lista_nomes, state="readonly").pack(
            fill="x")

        # Status
        self.barra_progresso = ttk.Progressbar(self.root, orient="horizontal", length=100, mode="determinate")
        self.barra_progresso.pack(pady=20, padx=20, fill="x")
        tk.Label(self.root, textvariable=self.status_texto, font=("Segoe UI", 9), fg="gray").pack()

        # Botão Ação
        self.btn_traduzir = tk.Button(self.root, text="INICIAR TRADUÇÃO", font=("Segoe UI", 12, "bold"), bg="#4CAF50",
                                      fg="white", height=2, command=self.iniciar_traducao)
        self.btn_traduzir.pack(pady=20, padx=20, fill="x")

    def selecionar_arquivo(self):
        arquivo = filedialog.askopenfilename(filetypes=[("Arquivos PDF", "*.pdf")])
        if arquivo:
            self.caminho_arquivo.set(arquivo)

    def iniciar_traducao(self):
        if not self.caminho_arquivo.get():
            messagebox.showwarning("Aviso", "Por favor, selecione um arquivo PDF.")
            return

        self.btn_traduzir.config(state="disabled", bg="#a5d6a7")
        self.atualizar_status(0, "Inicializando motores de tradução...")

        # Mapeia os códigos de idioma ("Inglês" -> "en")
        cod_origem = Config.IDIOMAS[self.idioma_origem.get()]
        cod_destino = Config.IDIOMAS[self.idioma_destino.get()]
        arquivo = self.caminho_arquivo.get()

        # Instancia o serviço de Lógica injetando os parâmetros
        servico = PDFTranslatorService(cod_origem, cod_destino)

        # Inicia a thread passando os callbacks para a interface ser notificada
        threading.Thread(
            target=servico.traduzir_arquivo,
            args=(arquivo, self.atualizar_status, self.finalizar_sucesso, self.finalizar_erro),
            daemon=True
        ).start()

    # Callbacks (Comunicação da Lógica para a Interface)
    def atualizar_status(self, valor: float, texto: str):
        self.root.after(0, lambda: self._update_ui(valor, texto))

    def _update_ui(self, valor: float, texto: str):
        self.barra_progresso['value'] = valor
        self.status_texto.set(texto)

    def finalizar_sucesso(self, caminho: str):
        self.root.after(0, lambda: self._sucesso_ui(caminho))

    def _sucesso_ui(self, caminho: str):
        self.status_texto.set("Concluído!")
        self.barra_progresso['value'] = 100
        self.btn_traduzir.config(state="normal", bg="#4CAF50")
        messagebox.showinfo("Sucesso", f"Arquivo salvo em:\n{caminho}")

    def finalizar_erro(self, erro: str):
        self.root.after(0, lambda: self._erro_ui(erro))

    def _erro_ui(self, erro: str):
        self.status_texto.set("Erro na tradução.")
        self.btn_traduzir.config(state="normal", bg="#4CAF50")
        messagebox.showerror("Erro Crítico", f"Ocorreu um erro:\n{erro}")


