from cryptography.fernet import Fernet

class CryptoAES:
    def __init__(self):
        # criar uma nova chave criptográfica aleatória toda vez que o app inicia
        self.key = Fernet.generate_key()
        self.cipher = Fernet(self.key)

    def encrypt(self, text: str) -> str:
        encrypt_bytes = self.cipher.encrypt(text.encode('utf-8'))
        return encrypt_bytes.decode('utf-8')

    def decrypt(self, encrypt_text: str) -> str:
        decrypt_bytes = self.cipher.decrypt(encrypt_text.encode('utf-8'))
        return decrypt_bytes.decode('utf-8')