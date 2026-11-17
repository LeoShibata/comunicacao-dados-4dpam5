import customtkinter as ctk
from crypto_aes import CryptoAES
from encoder_pam5 import encoderPAM5

# Configurações de tema da interface
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Codificação de Linha - 4D-PAM5")
        self.geometry("900x700")

        # Instancia as classes lógicas
        self.crypto = CryptoAES()
        self.encoder = encoderPAM5()

        self.setup_ui()

    def setup_ui(self):
        # --- Entrada de Dados ---
        self.lbl_msg = ctk.CTkLabel(self, text="Mensagem Escrita:", font=("Arial", 14, "bold"))
        self.lbl_msg.pack(pady=(15, 5))
        
        self.ent_msg = ctk.CTkEntry(self, width=500, placeholder_text="Digite a mensagem aqui...")
        self.ent_msg.pack(pady=5)

        self.btn_process = ctk.CTkButton(self, text="Processar Dados", command=self.processar_fase1)
        self.btn_process.pack(pady=15)

        # --- Exibição de Dados ---
        self.lbl_crypto = ctk.CTkLabel(self, text="Mensagem Criptografada (AES):")
        self.lbl_crypto.pack()
        self.txt_crypto = ctk.CTkTextbox(self, height=60, width=700)
        self.txt_crypto.pack(pady=5)

        self.lbl_bin = ctk.CTkLabel(self, text="Mensagem em Binário (ASCII Estendido):")
        self.lbl_bin.pack()
        self.txt_bin = ctk.CTkTextbox(self, height=60, width=700)
        self.txt_bin.pack(pady=5)
        
        self.lbl_pam5 = ctk.CTkLabel(self, text="Mensagem Aplicado o Algoritmo (Símbolos 4D-PAM5):")
        self.lbl_pam5.pack()
        self.txt_pam5 = ctk.CTkTextbox(self, height=60, width=700)
        self.txt_pam5.pack(pady=5)

        # --- Área do Gráfico ---
        self.frame_grafico = ctk.CTkFrame(self, height=200, width=700)
        self.frame_grafico.pack(pady=15, fill="both", expand=True, padx=100)
        self.lbl_grafico = ctk.CTkLabel(self.frame_grafico, text="[ O gráfico de forma de onda será renderizado aqui após implementado ]")
        self.lbl_grafico.pack(expand=True)

    def processar_fase1(self):
        texto_original = self.ent_msg.get()
        if not texto_original:
            return

        # Aplica Criptografia
        texto_cifrado = self.crypto.encrypt(texto_original)
        self.txt_crypto.delete("1.0", "end")
        self.txt_crypto.insert("end", texto_cifrado)

        # Converte o texto cifrado para Binário via ASCII Estendido
        binario = self.encoder.text_to_binary(texto_cifrado)
        self.txt_bin.delete("1.0", "end")
        self.txt_bin.insert("end", binario)
        
        # Preparação para a implementação do algoritmo 4D-PAM5
        self.txt_pam5.delete("1.0", "end")
        self.txt_pam5.insert("end", "Aguardando implementação matemática do 4D-PAM5...")

if __name__ == "__main__":
    app = App()
    app.mainloop()