from ..infra.database import DBSession
from ..core.exceptions import BookNotFound, ISBNYaRegistrado
from sqlalchemy.exc import IntegrityError
from .repository import LibroRepositorio
from .schema import LibroCrear, LibroActualizar
from .models import Libro, Tipo


class LibroServicio:
    def __init__(
    self,
    session: DBSession,
    repo: LibroRepositorio
    ) -> None:
        self._session = session
        self._repo = repo
    
    def crear_libro(self, payload: LibroCrear, id_creador: int, tipo: Tipo = Tipo.PRIVADO) -> Libro:
        libro = Libro(
            titulo=payload.titulo,
            genero=payload.genero,
            isbn=payload.isbn,
            num_paginas=payload.num_paginas,
            id_creador=id_creador,
            tipo=tipo
        )

        try:
            libro_db = self._repo.guardar(libro)
            self._session.commit()
        except IntegrityError:
            self._session.rollback()
            raise ISBNYaRegistrado()
        return libro_db

    def obtener_libros_usuario(self, id_creador: int) -> list[Libro]:
        libros = self._repo.listar_por_creador(id_creador)
        if libros is None:
            return []
        return libros

    def buscar_disponibles(self, id_usuario: int, q: str) -> list[Libro]:
        q = (q or "").strip()
        if not q:
            return []
        return self._repo.buscar_disponibles(id_usuario, q)

    def obtener_libro(self, id_libro: int, id_usuario: int) -> Libro:
        libro = self._repo.leer_por_id(id_libro)
        if libro is None or (libro.id_creador != id_usuario and libro.tipo == Tipo.PRIVADO):
            raise BookNotFound(id_libro=id_libro)
        return libro

    def actualizar_libro(self, id_libro: int, payload: LibroActualizar, id_actual: int) -> Libro:
        libro = self._obtener_propio(id_libro, id_actual)
        campos_update = payload.model_dump(exclude_unset=True)

        for k, v in campos_update.items():
            setattr(libro, k, v)

        self._session.commit()
        return libro

    def eliminar_libro(self, id_libro: int, id_actual: int) -> Libro:
        libro = self._obtener_propio(id_libro, id_actual)
        libro.activo = False
        self._session.commit()
        return libro

    def _obtener_propio(self, id_libro: int, id_actual: int) -> Libro:
        libro = self.obtener_libro(id_libro, id_usuario=id_actual)
        if libro.id_creador != id_actual:
            raise BookNotFound(id_libro=id_libro)
        return libro