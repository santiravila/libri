from .models import Usuario, Rol
from .schema import UsuarioCrear, UsuarioActualizar, UsuarioLogin
from .repository import UsuarioRepositorio
from ..core.hashing import EstrategiaHash
from ..core.exceptions import UserNotFoundError, InvalidCredentialsError, EmailYaRegistrado
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError


class UsuarioServicio:
    def __init__(
            self,
            repo: UsuarioRepositorio,
            session: Session,
            hasher: EstrategiaHash
        ) -> None:
        self._repo = repo
        self._session = session
        self._hasher = hasher

    def crear_usuario(self, payload: UsuarioCrear) -> Usuario:
        nuevo_usuario = Usuario(
            nombre = payload.nombre,
            email = payload.email,
            password_hash = self._hasher.hash(payload.password),
        )

        try:
            usuario_db = self._repo.guardar_usuario(nuevo_usuario)
            self._session.commit()
        except IntegrityError:
            self._session.rollback()
            raise EmailYaRegistrado()
        return usuario_db

    def autenticar(self, payload: UsuarioLogin) -> Usuario:
        usuario = self._repo.cargar_por_email(payload.email)
        if usuario is None:
            raise InvalidCredentialsError("Email o contrasena incorrecta")
        if not usuario.activo or not self._hasher.verificar(usuario.password_hash, payload.password):
            raise InvalidCredentialsError("Email o contrasena incorrecta")
        return usuario


    def leer_usuario(self, user_id: int):
        usuario_db = self._repo.cargar_usuario(user_id=user_id)
        if usuario_db is None or not usuario_db.activo:
            raise UserNotFoundError(id_usuario=user_id)
        return usuario_db


    def eliminar_usuario(self, user_id: int):
        usuario = self.leer_usuario(user_id=user_id)    
        usuario.activo = False
        self._session.commit()
        return usuario


    def actualizar_usuario(self, user_id: int, payload: UsuarioActualizar):
        update_fields = payload.model_dump(exclude_unset=True)
        usuario = self.leer_usuario(user_id=user_id)

        for key, value in update_fields.items():
            if key == "password":
                usuario.password_hash = self._hasher.hash(value)
            else:
                setattr(usuario, key, value)

        self._session.commit()
        return usuario

    def promover_a_admin(self, user_id: int) -> Usuario:
        usuario = self.leer_usuario(user_id=user_id)
        usuario.rol = Rol.ADMIN
        self._session.commit()
        return usuario
