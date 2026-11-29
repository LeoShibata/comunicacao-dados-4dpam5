class CifraSimples:
    # Caracteres imprimíveis da tabela ISO-8859-1 (ASCII Estendido)
    ALFABETO = "".join(
        chr(c) for c in list(range(32, 127)) + [i for i in range(161, 256) if i != 173]
    )

    def __init__(self, deslocamento: int = 3):
        self.deslocamento = deslocamento

    def _transformar(self, texto: str, passo: int) -> str:
        tamanho = len(self.ALFABETO)
        resultado = []
        for caractere in texto:
            indice = self.ALFABETO.find(caractere)
            if indice != -1:
                resultado.append(self.ALFABETO[(indice + passo) % tamanho])
            else:
                resultado.append(caractere)
        return "".join(resultado)

    def cifrar(self, texto: str) -> str:
        return self._transformar(texto, self.deslocamento)

    def decifrar(self, texto: str) -> str:
        return self._transformar(texto, -self.deslocamento)