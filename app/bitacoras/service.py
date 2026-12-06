from ..infra.database import DBSession
from ..libros.service import LibroServicio
from ..core.exceptions import ConflictoLibro, BitacoraNotFound
from .models import Bitacora
from .repository import BitacoraRepositorio
from .schema import BitacoraCrear, BitacoraActualizar
from datetime import datetime



class BitacoraServicio:
    def __init__(
        self,
        session: DBSession,
        repo: BitacoraRepositorio,
        servicio_libros: LibroServicio
    ) -> None:
        self._session = session
        self._repo = repo
        self._servicio_libros = servicio_libros

    def agregar_libro(self, id_usuario: int, payload: BitacoraCrear) -> Bitacora:
        #dudoso, pero la dependencia es Libros -> Bitacora al menos
        # raise BookNotFound por si solo, lo maneja el exception handler
        self._servicio_libros.obtener_libro(id_libro=payload.id_libro, id_usuario=id_usuario) 
        existente = self._repo.buscar_por_usuario_y_libro(id_usuario, payload.id_libro)
        if existente:
            raise ConflictoLibro(id_libro=payload.id_libro)

        entrada_bitacora = Bitacora(
            id_usuario=id_usuario,
            id_libro=payload.id_libro,
            estado=payload.estado,
            calificacion=payload.calificacion
        )

        entrada_db = self._repo.guardar(entrada_bitacora)
        self._session.commit()
        return entrada_db

    def listar(self, id_usuario) -> list[Bitacora]:
        entradas_usuario = self._repo.listar_por_usuario(id_usuario)
        return entradas_usuario

    def obtener_propia(self, id_bitacora, id_usuario) -> Bitacora:
        entrada = self._repo.leer_por_id(id_bitacora)
        if entrada is None or entrada.id_usuario != id_usuario:
            raise BitacoraNotFound(id_usuario=id_usuario)
        return entrada

    def actualizar(self, id_bitacora, id_usuario, payload: BitacoraActualizar) -> Bitacora:
        bitacora = self.obtener_propia(id_bitacora=id_bitacora, id_usuario=id_usuario)
        update_fields = payload.model_dump(exclude_unset=True)

        for k, v in update_fields.items():
            setattr(bitacora, k, v)

        self._session.commit()
        return bitacora

    def eliminar(self, id_bitacora, id_usuario) -> Bitacora:
        bitacora = self.obtener_propia(id_bitacora, id_usuario)
        bitacora.eliminado_en = datetime.now()
        self._session.commit()
        return bitacora