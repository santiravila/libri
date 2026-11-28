from ..infra.database import DBSession
from .repository import LibroRepositorio
from .service import LibroServicio
from typing import Annotated
from fastapi import Depends

def get_service_dep(
    session: DBSession,
) -> LibroServicio:
    repo = LibroRepositorio(session)
    return LibroServicio(repo=repo, session=session)

ServiceDep = Annotated[LibroServicio, Depends(get_service_dep)]