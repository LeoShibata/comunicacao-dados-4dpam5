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
