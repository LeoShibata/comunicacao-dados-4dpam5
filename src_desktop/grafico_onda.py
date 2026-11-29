import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class GraficoOnda(ctk.CTkFrame):
    CORES = ["#3b8ed0", "#2ecc71", "#f39c12", "#e74c3c"]

    def __init__(self, pai):
        super().__init__(pai)
        self.lbl_titulo = ctk.CTkLabel(self, text="Forma de Onda 4D-PAM5", font=("Arial", 13, "bold"))
        self.lbl_titulo.pack(anchor="w", padx=10, pady=(8, 2))

        self.figura = Figure(figsize=(6, 4.8), dpi=100, facecolor="#2b2b2b")
        self.eixos = self.figura.subplots(4, 1, sharex=True)
        self.figura.subplots_adjust(left=0.11, right=0.97, top=0.96, bottom=0.10, hspace=0.25)

        self.tela = FigureCanvasTkAgg(self.figura, master=self)
        self.tela.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.limpar_grafico()

    def definir_titulo(self, titulo: str):
        self.lbl_titulo.configure(text=titulo)

    def _estilizar(self, eixo, indice: int):
        eixo.set_facecolor("#1e1e1e")
        eixo.set_ylim(-2.6, 2.6)
        eixo.set_yticks([-2, -1, 0, 1, 2])
        eixo.set_ylabel(f"Fio {indice + 1} (V)", color="#dcdcdc", fontsize=8)
        eixo.tick_params(colors="#b0b0b0", labelsize=8)
        eixo.axhline(0, color="#666666", linestyle="--", linewidth=0.8)
        eixo.grid(True, color="#3a3a3a", linestyle=":", linewidth=0.7)

    def limpar_grafico(self):
        for indice, eixo in enumerate(self.eixos):
            eixo.clear()
            self._estilizar(eixo, indice)
        self.eixos[-1].set_xlabel("Símbolos (1 byte = 4 fios)", color="#dcdcdc", fontsize=8)
        self.tela.draw()

    def plotar_simbolos(self, simbolos: list[list[int]]):
        if not simbolos:
            self.limpar_grafico()
            return

        total = len(simbolos)
        x = list(range(total + 1))
        for indice, eixo in enumerate(self.eixos):
            eixo.clear()
            self._estilizar(eixo, indice)
            fio = [s[indice] for s in simbolos]
            eixo.step(x, fio + [fio[-1]], where="post", color=self.CORES[indice], linewidth=1.8)
            eixo.set_xlim(0, total)

        self.eixos[-1].set_xlabel(f"Intervalo de Símbolo ({total} bytes)", color="#dcdcdc", fontsize=8)
        self.tela.draw()