import customtkinter as ctk
from crypto import CifraSimples
from codificador_pam5 import CodificadorPAM5
from comunicacao_serial import ComunicacaoSerial
from grafico_onda import GraficoOnda

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class Aplicativo(ctk.CTk):
    MODO_ENVIO = "Envio (Master)"
    MODO_RECEPCAO = "Recepção (Slave)"

    ROTULOS_MODO = {
        MODO_ENVIO: (
            "1. Mensagem Original:",
            "2. Mensagem Cifrada (Cifra de César):",
            "3. Binário (ISO-8859-1):",
            "4. Símbolos 4D-PAM5 (4 fios em Volts):",
        ),
        MODO_RECEPCAO: (
            "1. Símbolos 4D-PAM5 Recebidos:",
            "2. Binário Recuperado:",
            "3. Texto Cifrado (ISO-8859-1):",
            "4. Mensagem Final Decodificada:",
        ),
    }

    TEXTOS_BOTAO = {
        MODO_ENVIO: [
            "1. Cifrar (César)",
            "2. Gerar Binário",
            "3. Aplicar 4D-PAM5 + Gráfico",
            "4. Enviar via ESP32",
        ],
        MODO_RECEPCAO: [
            "1. Decodificar 4D-PAM5",
            "2. Binário -> ASCII",
            "3. Decifrar (César)",
        ],
    }

    def __init__(self):
        super().__init__()
        self.title("Comunicação de Dados - 4D-PAM5")
        self.geometry("1100x660")
        self.minsize(960, 580)
        self.protocol("WM_DELETE_WINDOW", self._ao_fechar)

        self.cifra = CifraSimples(deslocamento=3)
        self.codificador = CodificadorPAM5()
        self.serial = ComunicacaoSerial(
            ao_receber_simbolos=self._ao_receber_da_serial,
            ao_erro=self._ao_erro_serial,
        )

        self.modo = self.MODO_ENVIO
        self.etapa = 0
        self.texto_cifrado = ""
        self.binario = ""
        self.simbolos: list[list[int]] = []

        self._montar_interface()
        self._aplicar_modo(self.MODO_ENVIO)

    def _montar_interface(self):
        # --- Barra Superior (Modo + Porta Serial) ---
        topo = ctk.CTkFrame(self)
        topo.pack(fill="x", padx=12, pady=(10, 6))

        self.seletor_modo = ctk.CTkSegmentedButton(
            topo,
            values=[self.MODO_ENVIO, self.MODO_RECEPCAO],
            command=self._aplicar_modo,
        )
        self.seletor_modo.set(self.MODO_ENVIO)
        self.seletor_modo.pack(side="left", padx=(10, 16), pady=8)

        portas = self.serial.listar_portas() or ["Sem porta"]
        self.combo_porta = ctk.CTkComboBox(topo, values=portas, width=130)
        self.combo_porta.set(portas[0])
        self.combo_porta.pack(side="left", padx=4, pady=8)

        ctk.CTkButton(topo, text="↻", width=34, command=self._atualizar_portas).pack(
            side="left", padx=2, pady=8
        )
        self.btn_conectar = ctk.CTkButton(
            topo, text="Conectar", width=100, command=self._alternar_conexao
        )
        self.btn_conectar.pack(side="left", padx=6, pady=8)

        self.lbl_conexao = ctk.CTkLabel(topo, text="Desconectado", text_color="#f58b8b")
        self.lbl_conexao.pack(side="right", padx=12)

        # --- Corpo Principal (Esquerda: 4 campos | Direita: Gráfico) ---
        corpo = ctk.CTkFrame(self, fg_color="transparent")
        corpo.pack(fill="both", expand=True, padx=12, pady=4)
        corpo.grid_columnconfigure(0, weight=4, uniform="col")
        corpo.grid_columnconfigure(1, weight=5, uniform="col")
        corpo.grid_rowconfigure(0, weight=1)

        esquerda = ctk.CTkFrame(corpo, fg_color="transparent")
        esquerda.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.rotulos: list[ctk.CTkLabel] = []
        self.campos: list[ctk.CTkTextbox] = []
        alturas = [60, 70, 85, 110]

        for altura in alturas:
            lbl = ctk.CTkLabel(esquerda, text="", font=("Arial", 12, "bold"))
            lbl.pack(anchor="w", pady=(4, 2))
            caixa = ctk.CTkTextbox(esquerda, height=altura)
            caixa.pack(fill="x", pady=(0, 6))
            self.rotulos.append(lbl)
            self.campos.append(caixa)

        # --- Controles de Etapa ---
        acoes = ctk.CTkFrame(esquerda, fg_color="transparent")
        acoes.pack(fill="x", pady=(10, 0))

        self.btn_avancar = ctk.CTkButton(acoes, text="", height=38, command=self._avancar_etapa)
        self.btn_avancar.pack(side="left", expand=True, fill="x", padx=(0, 6))

        self.btn_loopback = ctk.CTkButton(
            acoes,
            text="Loopback",
            width=85,
            height=38,
            fg_color="#4a4a4a",
            hover_color="#383838",
            command=self._enviar_loopback,
        )
        self.btn_loopback.pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            acoes,
            text="Limpar",
            width=75,
            height=38,
            fg_color="#3a3a3a",
            hover_color="#2c2c2c",
            command=self._limpar_tudo,
        ).pack(side="left")

        self.grafico = GraficoOnda(corpo)
        self.grafico.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        self.lbl_status = ctk.CTkLabel(self, text="Pronto.", anchor="w", text_color="#9ec5fe")
        self.lbl_status.pack(fill="x", padx=16, pady=(2, 8))

    # ==================== CONTROLE DE MODO E ESTADO ====================
    def _aplicar_modo(self, modo: str):
        self.modo = modo
        self.seletor_modo.set(modo)

        for lbl, texto in zip(self.rotulos, self.ROTULOS_MODO[modo]):
            lbl.configure(text=texto)

        self.grafico.definir_titulo(
            "Sinal Transmitido (4D-PAM5)" if modo == self.MODO_ENVIO else "Sinal Recebido (4D-PAM5)"
        )

        if modo == self.MODO_ENVIO:
            self.btn_loopback.pack(side="left", padx=(0, 6))
        else:
            self.btn_loopback.pack_forget()

        self._limpar_tudo()

    def _limpar_tudo(self):
        self.etapa = 0
        self.texto_cifrado = ""
        self.binario = ""
        self.simbolos = []
        for caixa in self.campos:
            caixa.delete("1.0", "end")
        self.grafico.limpar_grafico()
        self._atualizar_botao_principal()
        self._definir_status(
            "Digite a mensagem no campo 1 e avance as etapas."
            if self.modo == self.MODO_ENVIO
            else "Aguardando pacote do ESP32 Slave..."
        )

    def _atualizar_botao_principal(self):
        passos = self.TEXTOS_BOTAO[self.modo]
        indice = min(self.etapa, len(passos) - 1)
        eh_ultimo = self.etapa >= len(passos) - 1

        self.btn_avancar.configure(
            text=passos[indice],
            fg_color="#1f7a4c" if eh_ultimo else "#1f6aa5",
            hover_color="#175e3a" if eh_ultimo else "#144870",
        )

    def _avancar_etapa(self):
        if self.modo == self.MODO_ENVIO:
            self._avancar_envio()
        else:
            self._avancar_recepcao()

    # ==================== FLUXO DE ENVIO ====================
    def _avancar_envio(self):
        if self.etapa == 0:
            original = self.campos[0].get("1.0", "end-1c").strip("\r\n")
            if not original:
                self._definir_status("Digite uma mensagem no campo 1 primeiro.", erro=True)
                return
            self.texto_cifrado = self.cifra.cifrar(original)
            self._preencher(1, self.texto_cifrado)
            self.etapa = 1
            self._definir_status(f"Mensagem cifrada ({len(self.texto_cifrado)} caracteres).")

        elif self.etapa == 1:
            self.binario = self.codificador.texto_para_binario(self.texto_cifrado)
            self._preencher(2, self.binario)
            self.etapa = 2
            self._definir_status(f"Binário gerado ({len(self.binario.split())} bytes).")

        elif self.etapa == 2:
            self.simbolos = self.codificador.binario_para_4dpam5(self.binario)
            self._preencher(3, self.codificador.formatar_simbolos(self.simbolos))
            self.grafico.plotar_simbolos(self.simbolos)
            self.etapa = 3
            self._definir_status(f"4D-PAM5 pronto ({len(self.simbolos)} símbolos). Pronto para enviar.")

        elif self.etapa == 3:
            if not self.serial.conectado:
                self._definir_status("Conecte o ESP32 Master no topo ou clique em Loopback.", erro=True)
                return
            try:
                self.serial.enviar_simbolos(self.simbolos)
                self._definir_status(f"Enviado ao ESP32 Master ({len(self.simbolos)} símbolos)!")
            except Exception as erro:
                self._definir_status(f"Erro ao enviar pela Serial: {erro}", erro=True)

        self._atualizar_botao_principal()

    def _enviar_loopback(self):
        if not self.simbolos:
            self._definir_status("Avance até a etapa 3 (4D-PAM5 + Gráfico) antes do Loopback.", erro=True)
            return
        pacote = [list(s) for s in self.simbolos]
        self._carregar_recepcao(pacote, origem="Loopback")

    # ==================== FLUXO DE RECEPÇÃO ====================
    def _carregar_recepcao(self, simbolos: list[list[int]], origem: str = "ESP32"):
        if self.modo != self.MODO_RECEPCAO:
            self._aplicar_modo(self.MODO_RECEPCAO)
        else:
            self._limpar_tudo()

        self.simbolos = simbolos
        self._preencher(0, self.codificador.formatar_simbolos(simbolos))
        self.grafico.plotar_simbolos(simbolos)
        self._definir_status(f"Recebido via {origem} ({len(simbolos)} símbolos). Clique na etapa 1.")

    def _avancar_recepcao(self):
        if not self.simbolos:
            self._definir_status("Nenhum pacote recebido ainda.", erro=True)
            return

        if self.etapa == 0:
            self.binario = self.codificador.pam5_para_binario(self.simbolos)
            self._preencher(1, self.binario)
            self.etapa = 1
            self._definir_status("4D-PAM5 decodificado para binário.")

        elif self.etapa == 1:
            self.texto_cifrado = self.codificador.binario_para_texto(self.binario)
            self._preencher(2, self.texto_cifrado)
            self.etapa = 2
            self._definir_status("Binário convertido para ASCII estendido.")

        elif self.etapa == 2:
            mensagem = self.cifra.decifrar(self.texto_cifrado)
            self._preencher(3, mensagem)
            self.etapa = 3
            self._definir_status("Mensagem decifrada com sucesso!")

        self._atualizar_botao_principal()

    # ==================== SERIAL E AUXILIARES ====================
    def _atualizar_portas(self):
        portas = self.serial.listar_portas() or ["Sem porta"]
        self.combo_porta.configure(values=portas)
        self.combo_porta.set(portas[0])

    def _alternar_conexao(self):
        if self.serial.conectado:
            self.serial.desconectar()
            self.btn_conectar.configure(text="Conectar")
            self.lbl_conexao.configure(text="Desconectado", text_color="#f58b8b")
            return

        porta = self.combo_porta.get()
        if not porta or porta == "Sem porta":
            self._definir_status("Selecione uma porta COM válida.", erro=True)
            return

        try:
            self.serial.conectar(porta)
            self.btn_conectar.configure(text="Desconectar")
            self.lbl_conexao.configure(text=f"Conectado ({porta})", text_color="#2ecc71")
            self._definir_status(f"Conectado em {porta}.")
        except Exception as erro:
            self._definir_status(f"Falha ao abrir {porta}: {erro}", erro=True)

    def _ao_receber_da_serial(self, simbolos: list[list[int]]):
        self.after(0, self._carregar_recepcao, simbolos, "ESP32")

    def _ao_erro_serial(self, mensagem: str):
        self.after(0, self._definir_status, mensagem, True)

    def _preencher(self, indice: int, texto: str):
        self.campos[indice].delete("1.0", "end")
        self.campos[indice].insert("end", texto)

    def _definir_status(self, mensagem: str, erro: bool = False):
        self.lbl_status.configure(
            text=mensagem,
            text_color="#f58b8b" if erro else "#9ec5fe",
        )

    def _ao_fechar(self):
        self.serial.desconectar()
        self.quit()
        self.destroy()


if __name__ == "__main__":
    app = Aplicativo()
    app.mainloop()