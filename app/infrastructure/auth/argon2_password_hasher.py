from asyncio import to_thread

# The argon2 module is provided by the argon2-cffi distribution.
# noinspection PyPackageRequirements
from argon2 import PasswordHasher as Argon2
from argon2.exceptions import VerifyMismatchError

from domain.auth.value_objects import PasswordHash


class Argon2PasswordHasher:
    def __init__(self) -> None:
        self._argon2 = Argon2()

    async def hash(self, password: str) -> PasswordHash:
        encoded = await to_thread(lambda: self._argon2.hash(password))
        return PasswordHash(encoded)

    async def verify(self, password: str, password_hash: PasswordHash) -> bool:
        try:
            return await to_thread(
                lambda: self._argon2.verify(password_hash.to_raw(), password)
            )
        except VerifyMismatchError:
            return False