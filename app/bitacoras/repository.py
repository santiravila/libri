from ..infra.database import DBSession
from .models import Bitacora
from sqlalchemy import select


class BitacoraRepositorio:
    def __init__(
        self,
        session: DBSession
    ) -> None:
        self._session = session

    def guardar(self, bitacora: Bitacora) -> Bitacora:
        self._session.add(bitacora)
        self._session.flush()
        self._session.refresh(bitacora)
        return bitacora

    def leer_por_id(self, id_bitacora: int) -> Bitacora | None:
        bitacora = self._session.get(Bitacora, id_bitacora)
        if bitacora is None or bitacora.eliminado_en is not None:
            return None
        return bitacora

    def listar_por_usuario(self, id_usuario: int) -> list[Bitacora]:
        stmt = select(Bitacora).where(
            Bitacora.id_usuario == id_usuario, 
            Bitacora.eliminado_en == None
        )
        bitacoras_usuario = self._session.scalars(stmt)
        if bitacoras_usuario is None:
            return []
        return list(bitacoras_usuario)
 
    def buscar_por_usuario_y_libro(self, id_usuario: int, id_libro: int) -> list[Bitacora]:
        stmt = select(Bitacora).where(
            Bitacora.id_usuario == id_usuario,
            Bitacora.id_libro == id_libro, 
            Bitacora.eliminado_en == None
        )
        bitacoras_usuario = self._session.scalars(stmt)
        if bitacoras_usuario is None:
            return []
        return list(bitacoras_usuario)
