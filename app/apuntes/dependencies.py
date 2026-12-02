from ..infra.database import DBSession
from .repository import ApunteRepositorio
from .service import ApunteServicio
from ..bitacoras.dependencies import ServiceDep as ServicioBitacoraDep
from typing import Annotated
from fastapi import Depends


def get_service_dep(session: DBSession, servicio_bitacora: ServicioBitacoraDep):
    # reutilizamos el ServiceDep de bitácoras (misma sesión de la request):
    # así no reconstruimos a mano toda la cadena libros/bitácora.
    repo = ApunteRepositorio(session=session)
    return ApunteServicio(session=session, repo=repo, servicio_bitacora=servicio_bitacora)

ServiceDep = Annotated[ApunteServicio, Depends(get_service_dep)]
