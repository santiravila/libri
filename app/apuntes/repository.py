from ..infra.database import DBSession
from .models import Apunte
from sqlalchemy import select


class ApunteRepositorio:
    def __init__(
        self,
        session: DBSession
    ) -> None:
        self.session = session

    def guardar(self, apunte: Apunte) -> Apunte:
        self.session.add(apunte)
        self.session.flush()
        self.session.refresh(apunte)
        return apunte

    def leer_por_id(self, id_apunte: int) -> Apunte | None:
        apunte = self.session.get(Apunte, id_apunte)
        if apunte is not None and apunte.eliminado_en is not None:
            return None
        return apunte

    def listar_por_bitacora(self, id_bitacora: int) -> list[Apunte]:
        stmt = select(Apunte).where(
            Apunte.id_bitacora == id_bitacora,
            Apunte.eliminado_en != None
        )
        return list(self.session.scalars(stmt))

    def borrar(self, apunte: Apunte) -> None:
        self.session.delete(apunte)
