import glob  # <-- ADICIONADO
import sys   # <-- ADICIONADO
import threading
import serial
import serial.tools.list_ports


class ComunicacaoSerial:
    TENSOES_VALIDAS = {-2, -1, 0, 1, 2}

    def __init__(self, ao_receber_simbolos=None, ao_erro=None):
        self.porta: serial.Serial | None = None
        self.ao_receber_simbolos = ao_receber_simbolos
        self.ao_erro = ao_erro
        self._rodando = False
        self._thread: threading.Thread | None = None

    @staticmethod
    def listar_portas() -> list[str]:  # <-- SUBSTITUÍDO AQUI
        if sys.platform.startswith("linux"):
            portas = sorted(glob.glob("/dev/ttyACM*") + glob.glob("/dev/ttyUSB*"))
            if portas:
                return portas

        return [
            p.device
            for p in serial.tools.list_ports.comports()
            if not p.device.startswith("/dev/ttyS")
        ]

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
