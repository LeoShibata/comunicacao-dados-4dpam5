class CodificadorPAM5:
    MAPA_PARA_TENSAO = {0: -2, 1: -1, 2: 1, 3: 2}
    MAPA_DE_TENSAO = {-2: 0, -1: 1, 1: 2, 2: 3}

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
            digitos = [(valor >> 6) & 3, (valor >> 4) & 3, (valor >> 2) & 3, valor & 3]
            simbolos.append([cls.MAPA_PARA_TENSAO[d] for d in digitos])
        return simbolos

    @classmethod
    def pam5_para_binario(cls, simbolos: list[list[int]]) -> str:
        saida = []
        for tensoes in simbolos:
            d = [cls.MAPA_DE_TENSAO[v] for v in tensoes]
            valor = (d[0] << 6) | (d[1] << 4) | (d[2] << 2) | d[3]
            saida.append(f"{valor:08b}")
        return " ".join(saida)

    @staticmethod
    def formatar_simbolos(simbolos: list[list[int]]) -> str:
        return ", ".join(str(s) for s in simbolos)