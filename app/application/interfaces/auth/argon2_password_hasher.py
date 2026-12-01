from asyncio import to_thread

# The argon2 module is provided by the argon2-cffi distribution.
# noinspection PyPackageRequirements
from argon2 import PasswordHasher as Argon2

from domain.auth.value_objects import PasswordHash


class Argon2PasswordHasher:
    def __init__(self) -> None:
        self._argon2 = Argon2()

    async def hash(self, password: str) -> PasswordHash:
        encoded = await to_thread(lambda: self._argon2.hash(password))
        return PasswordHash(encoded)
