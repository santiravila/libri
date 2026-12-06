from ..infra.database import DBSession
from .models import Libro, Tipo
from sqlalchemy import select, or_


class LibroRepositorio:
    def __init__(
        self,
        session: DBSession    
    ) -> None:
        self._session = session

    def guardar(self, libro: Libro) -> Libro:
        self._session.add(libro)
        self._session.flush()
        self._session.refresh(libro)
        
        return libro

    def leer_por_id(self, id_libro: int) -> Libro | None:
        libro = self._session.get(Libro, id_libro)

        return libro

    def listar_por_creador(self, id_creador: int) -> list[Libro] | None:
        stmt = select(Libro).where(
            Libro.activo.is_(True), Libro.id_creador == id_creador
        )

        return list(self._session.scalars(stmt))

    def buscar_disponibles(self, id_usuario: int, q: str) -> list[Libro]:
        patron = f"%{q}%"
        stmt = (
            select(Libro)
            .where(
                Libro.activo.is_(True),
                or_(Libro.tipo == Tipo.PUBLICO, Libro.id_creador == id_usuario),
                or_(Libro.titulo.ilike(patron), Libro.isbn.ilike(patron)),
            )
            .limit(50)
        )
        return list(self._session.scalars(stmt))
        
