from typing import Protocol


class Cipher(Protocol):
    def encrypt(self, value: str) -> str:
        ...

    def decrypt(self, ciphertext: str) -> str:
        ...