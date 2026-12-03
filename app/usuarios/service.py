from .schema import UsuarioCrear, UsuarioActualizar, UsuarioLogin
from .models import Usuario, Rol
from .repository import UsuarioRepositorio
from ..core.security import hash_password, verify_password
from ..core.exceptions import UserNotFoundError, InvalidCredentialsError, EmailYaRegistrado
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError


class UsuarioServicio:
    def __init__(
            self, 
            repo: UsuarioRepositorio, 
            session: Session
        ) -> None:
        self.repo = repo #proteger
        self.session = session

    def crear_usuario(self, payload: UsuarioCrear) -> Usuario:
        nuevo_usuario = Usuario(
            nombre = payload.nombre,
            email = payload.email,
            password_hash = hash_password(payload.password),
        )

        try:
            usuario_db = self.repo.guardar_usuario(nuevo_usuario)
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise EmailYaRegistrado()
        return usuario_db

    def autenticar(self, payload: UsuarioLogin) -> Usuario:
        usuario = self.repo.cargar_por_email(payload.email)
        if usuario is None:
            raise InvalidCredentialsError("Email o contrasena incorrecta")
        if not usuario.activo or not verify_password(usuario.password_hash, payload.password):
            raise InvalidCredentialsError("Email o contrasena incorrecta")
        return usuario


    def leer_usuario(self, user_id: int):
        usuario_db = self.repo.cargar_usuario(user_id=user_id)
        if usuario_db is None:
            raise UserNotFoundError(id_usuario=user_id)
        return usuario_db


    def eliminar_usuario(self, user_id: int):
        usuario = self.leer_usuario(user_id=user_id)
        usuario.activo = False
        self.session.commit()
        return usuario


    def actualizar_usuario(self, user_id: int, payload: UsuarioActualizar):
        update_fields = payload.model_dump(exclude_unset=True)
        usuario = self.leer_usuario(user_id=user_id)

        for key, value in update_fields.items():
            setattr(usuario, key, value)

        self.session.commit()
        return usuario

    def promover_a_admin(self, user_id: int) -> Usuario:
        usuario = self.leer_usuario(user_id=user_id)
        usuario.rol = Rol.ADMIN
        self.session.commit()
        return usuario
