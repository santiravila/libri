from app.core.hashing import EstrategiaHash
from app.usuarios.models import Usuario, Rol
from app.bitacoras.models import Bitacora
from app.libros.models import Libro
from app.apuntes.models import Apunte
from app.core.exceptions import BookNotFound, SesionNotFound
from sqlalchemy.exc import IntegrityError
from datetime import datetime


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
        
        if usuario.creado_en is None:
            usuario.creado_en = datetime.now()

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


class BrokenUserService:
    def crear_usuario(self, usuario):
        raise RuntimeError("secret-internal-detail")


class BitacoraFakeRepo:
    def __init__(self) -> None:
        self.bitacoras: list[Bitacora] = []

    def guardar(self, bitacora: Bitacora) -> Bitacora:
        if len(self.bitacoras) == 0:
            bitacora.id = 1
            self.bitacoras.append(bitacora)
            return bitacora
    
        new_id = max([u.id for u in self.bitacoras]) + 1
        bitacora.id = new_id
        self.bitacoras.append(bitacora)
        return bitacora

    def buscar_por_usuario_y_libro(self, id_usuario: int, id_libro: int) -> list[Bitacora]:
        matching_bitacoras = []
        for bitacora in self.bitacoras:
            if bitacora.id_usuario == id_usuario and bitacora.id_libro == id_libro and bitacora.eliminado_en is None:
                matching_bitacoras.append(bitacora)
        return matching_bitacoras

    def leer_por_id(self, id_bitacora: int) -> Bitacora | None:
        for bitacora in self.bitacoras:
            if bitacora.id == id_bitacora and bitacora.eliminado_en is None:
                return bitacora
        return None


class LibroFakeService:
    def __init__(self, visibles: set[tuple[int, int]] | None = None) -> None:
        self.visibles = visibles or set()

    def obtener_libro(self, id_libro: int, id_usuario: int):
        if (id_libro, id_usuario) not in self.visibles:
            raise BookNotFound(id_libro=id_libro)
        return Libro(id=id_libro)
    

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


class SesionServicioFake:
    def __init__(self) -> None:
        self.tokens: dict[str, int] = {}
        
    def validar_token(self, token_crudo: str) -> int:
        if token_crudo not in self.tokens:
            raise SesionNotFound()
        return self.tokens[token_crudo]

class ApunteFakeRepo:
    """
    fake apunte repo. Only guardar: the api tests only create apuntes.
    """
    def __init__(self) -> None:
        self.apuntes: list[Apunte] = []

    def guardar(self, apunte: Apunte) -> Apunte:
        apunte.id = len(self.apuntes) + 1
        self.apuntes.append(apunte)
        return apunte
