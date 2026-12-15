from app.core.hashing import EstrategiaHash
from app.usuarios.models import Usuario, Rol
from sqlalchemy.exc import IntegrityError


class FakeHasher(EstrategiaHash):
    """
    fake hasher. Implements parent interface trivially and deterministically.
    """
    
    def hash(self, password: str) -> str:
        return "$test" + password

    def verificar(self, saved_hash: str, password: str) -> bool:
        return self.hash(password) == saved_hash

    def necesita_rehash(self, hash_guardado: str) -> bool:
        return False


class UsuarioFakeRepo:
    """
    fake user repo. 
    """
    def __init__(self) -> None:
        self.usuarios: list[Usuario] = []

    def guardar_usuario(self, usuario: Usuario) -> Usuario:
        if self.cargar_por_email(usuario.email) is not None:
            raise IntegrityError(
                statement="INSERT INTO usuarios (email) VALUES (:email)",
                params={"email": usuario.email},
                orig=Exception("UNIQUE constraint failed: usuarios.email")
            )

        if usuario.rol is None:
            usuario.rol = Rol.LECTOR
        if usuario.activo is None:
            usuario.activo = True

        if len(self.usuarios) == 0:
            usuario.id = 1
            self.usuarios.append(usuario)
            return usuario
            
        new_id = max([u.id for u in self.usuarios]) + 1
        usuario.id = new_id
        self.usuarios.append(usuario)
        return usuario

    def cargar_usuario(self, user_id: int) -> Usuario | None:
        for u in self.usuarios:
            if u.id == user_id:
                return u
        return None
    
    def cargar_por_email(self, email: str) -> Usuario | None:
        for u in self.usuarios:
            if u.email == email:
                return u
        return None


class FakeSession:
    """
    fake session.
    """
    def __init__(self) -> None:
        self.commits = 0
        self.rollbacks = 0

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1
