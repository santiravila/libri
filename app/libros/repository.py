from ..infra.database import DBSession
from .models import Libro
from sqlalchemy import select


class LibroRepositorio:
    def __init__(
        self,
        session: DBSession    
    ) -> None:
        self.session = session

    def guardar(self, libro: Libro) -> Libro:
        self.session.add(libro)
        self.session.flush()
        self.session.refresh(libro)
        
        return libro

    def leer_por_id(self, id_libro: int) -> Libro | None:
        libro = self.session.get(Libro, id_libro)

        return libro

    def listar_por_creador(self, id_creador: int) -> list[Libro] | None:
        stmt = select(Libro).where(
            Libro.activo.is_(True), Libro.id_creador == id_creador
        )

        return list(self.session.scalars(stmt))
        
