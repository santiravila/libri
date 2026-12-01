from ..infra.database import DBSession
from .repository import BitacoraRepositorio
from .service import BitacoraServicio
from ..libros.service import LibroServicio
from ..libros.repository import LibroRepositorio
from typing import Annotated
from fastapi import Depends


def get_service_dep(session: DBSession):
    # oh, importar repo y servicio de libros es horrible aca y todos esos imports.
    # posiblemente dificulte testeo. Ademas, un problema mas grave que veo ahora.
    # si en algun punto llamo un metodo que no sea de lectura del servicio de libros, hara commit
    # y eso rompera la atomiciad de mis transacciones para esta tabla
    repo_bitacora = BitacoraRepositorio(session=session)
    repo_libros = LibroRepositorio(session=session)
    servicio_libros = LibroServicio(session=session, repo=repo_libros)
    return BitacoraServicio(session=session, repo=repo_bitacora, servicio_libros=servicio_libros)

ServiceDep = Annotated[BitacoraServicio, Depends(get_service_dep)]