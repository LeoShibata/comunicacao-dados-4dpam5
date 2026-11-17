# Garante que acentos e caracteres especiais gerem os bytes corretos utilizando a tabela ASCII extendida
class encoderPAM5:
    @staticmethod
    def text_to_binary(text: str) -> str:
        binary_result = []
        for char in text:
            # Converte o caractere usando ASCII extendido
            byte_val = char.encode('iso-8859-1')[0]
            binary_result.append(f"{byte_val:08b}")

        return " ".join(binary_result)

    @staticmethod
    def binary_to_text(binary_str: str) -> str:
        binary_list = binary_str.split(" ")
        chars = []
        for bin_val in binary_list:
            if bin_val:
                byte_val = int(bin_val, 2)
                chars.append(bytes([byte_val]).decode('iso-8859-1'))

        return "".join(chars)