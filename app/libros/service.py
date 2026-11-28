from ..infra.database import DBSession
from .repository import LibroRepositorio
from .schema import LibroCrear, LibroActualizar
from .models import Libro


class LibroServicio:
    def __init__(
    self,
    session: DBSession,
    repo: LibroRepositorio
    ) -> None:
        self.session = session
        self.repo = repo
    
    def crear_libro(self, payload: LibroCrear, id_creador: int) -> Libro:
        libro = Libro(
            titulo=payload.titulo,
            genero=payload.genero,
            isbn=payload.isbn,
            num_paginas=payload.num_paginas,
            id_creador=id_creador
        )

        libro_db = self.repo.guardar(libro)        
        self.session.commit()
        return libro_db

    def obtener_libros_usuario(self, id_creador: int) -> list[Libro]: 
        libros = self.repo.listar_por_creador(id_creador)
        if libros is None:
            return []
        return libros

    def obtener_libro(self, id_libro: int) -> Libro:
        libro = self.repo.leer_por_id(id_libro)
        if libro is None:
            raise ValueError(f"No existe libro con id {id_libro}")
        return libro

    def actualizar_libro(self, id_libro: int, payload: LibroActualizar) -> Libro:
        libro = self.obtener_libro(id_libro)
        campos_update = payload.model_dump(exclude_unset=True)

        for k, v in campos_update.items():
            setattr(libro, k, v)

        self.session.commit()
        return libro

    def eliminar_libro(self, id_libro: int) -> Libro:
        libro = self.obtener_libro(id_libro)
        libro.activo = False
        self.session.commit()
        return libro