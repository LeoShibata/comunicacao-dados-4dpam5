import threading
import serial
import serial.tools.list_ports


class ComunicacaoSerial:
    # ALTERADO: incluído o nível 0 nas tensões válidas
    TENSOES_VALIDAS = {-2, -1, 0, 1, 2}

    def __init__(self, ao_receber_simbolos=None, ao_erro=None):
        self.porta: serial.Serial | None = None
        self.ao_receber_simbolos = ao_receber_simbolos
        self.ao_erro = ao_erro
        self._rodando = False
        self._thread: threading.Thread | None = None

    @staticmethod
    def listar_portas() -> list[str]:
        return [p.device for p in serial.tools.list_ports.comports()]

    @property
    def conectado(self) -> bool:
        return self.porta is not None and self.porta.is_open

    def conectar(self, nome_porta: str, baudrate: int = 115200):
        self.desconectar()
        self.porta = serial.Serial(nome_porta, baudrate=baudrate, timeout=0.2)
        self._rodando = True
        self._thread = threading.Thread(target=self._loop_leitura, daemon=True)
        self._thread.start()

    def desconectar(self):
        self._rodando = False
        if self.porta and self.porta.is_open:
            self.porta.close()
        self.porta = None

    def enviar_simbolos(self, simbolos: list[list[int]]):
        if not self.conectado:
            raise RuntimeError("Nenhuma porta serial conectada.")

        corpo = ";".join(",".join(str(v) for v in s) for s in simbolos)
        pacote = f"PAM5:{corpo}\n".encode("ascii")
        self.porta.write(pacote)
        self.porta.flush()

    def _loop_leitura(self):
        while self._rodando and self.conectado:
            try:
                linha_bytes = self.porta.readline()
                if not linha_bytes:
                    continue

                linha = linha_bytes.decode("ascii", errors="ignore").strip()
                if linha.startswith("PAM5:"):
                    simbolos = self._interpretar_pacote(linha)
                    if simbolos and self.ao_receber_simbolos:
                        self.ao_receber_simbolos(simbolos)
            except Exception as erro:
                if self._rodando and self.ao_erro:
                    self.ao_erro(f"Erro na leitura serial: {erro}")
                break

    @classmethod
    def _interpretar_pacote(cls, linha: str) -> list[list[int]]:
        conteudo = linha.removeprefix("PAM5:")
        simbolos = []
        for bloco in conteudo.split(";"):
            valores = [int(v) for v in bloco.split(",")]
            if len(valores) == 4 and all(v in cls.TENSOES_VALIDAS for v in valores):
                simbolos.append(valores)
        return simbolos


class CodificadorPAM5:
    # ALTERADO: mapeamento agora cobre os 5 níveis (base 5: dígitos 0 a 4)
    MAPA_PARA_TENSAO = {0: -2, 1: -1, 2: 0, 3: 1, 4: 2}
    MAPA_DE_TENSAO = {-2: 0, -1: 1, 0: 2, 1: 3, 2: 4}

    @staticmethod
    def texto_para_binario(texto: str) -> str:
        return " ".join(f"{b:08b}" for b in texto.encode("iso-8859-1"))

    @staticmethod
    def binario_para_texto(binario: str) -> str:
        dados = bytes(int(b, 2) for b in binario.split())
        return dados.decode("iso-8859-1")

    @classmethod
    def binario_para_4dpam5(cls, binario: str) -> list[list[int]]:
        simbolos = []
        for b in binario.split():
            valor = int(b, 2)
            # ALTERADO: converte o byte (0 a 255) em 4 dígitos na base 5
            digitos = [
                (valor // 125) % 5,
                (valor // 25) % 5,
                (valor // 5) % 5,
                valor % 5,
            ]
            simbolos.append([cls.MAPA_PARA_TENSAO[d] for d in digitos])
        return simbolos

    @classmethod
    def pam5_para_binario(cls, simbolos: list[list[int]]) -> str:
        saida = []
        for tensoes in simbolos:
            d = [cls.MAPA_DE_TENSAO[v] for v in tensoes]
            # ALTERADO: reconstrói o byte a partir dos 4 dígitos na base 5
            valor = (d[0] * 125) + (d[1] * 25) + (d[2] * 5) + d[3]
            saida.append(f"{valor:08b}")
        return " ".join(saida)

    @staticmethod
    def formatar_simbolos(simbolos: list[list[int]]) -> str:
        return ", ".join(str(s) for s in simbolos)
