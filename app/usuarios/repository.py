from .models import Usuario
from sqlalchemy import select
from sqlalchemy.orm import Session


class UsuarioRepositorio:
    def __init__(
        self,
        session: Session
            ) -> None:
        self._session = session

    def guardar_usuario(self, usuario: Usuario) -> Usuario:
        self._session.add(usuario)
        self._session.flush()
        self._session.refresh(usuario)

        return usuario

    def cargar_usuario(self, user_id: int) -> Usuario | None:
        usuario = self._session.get(Usuario, user_id)
        return usuario

    def cargar_por_email(self, email: str) -> Usuario | None:
        return self._session.scalar(
            select(Usuario).where(Usuario.email == email)
        )