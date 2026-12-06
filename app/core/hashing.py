from abc import ABC, abstractmethod
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError


class EstrategiaHash(ABC):
    @abstractmethod
    def hash(self, password: str) -> str: ...

    @abstractmethod
    def verificar(self, hash_guardado: str, password: str) -> bool: ...

    @abstractmethod
    def necesita_rehash(self, hash_guardado: str) -> bool: ...


class Argon2(EstrategiaHash):
    def __init__(self) -> None:
        self._ph = PasswordHasher()

    def hash(self, password: str) -> str:
        return self._ph.hash(password)

    def verificar(self, hash_guardado: str, password: str) -> bool:
        try:
            return self._ph.verify(hash_guardado, password)
        except (VerifyMismatchError, InvalidHashError, VerificationError):
            return False

    def necesita_rehash(self, hash_guardado: str) -> bool:
        return self._ph.check_needs_rehash(hash_guardado)
