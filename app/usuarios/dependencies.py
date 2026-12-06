from ..infra.database import DBSession
from ..core.hashing import EstrategiaHash, Argon2
from .repository import UsuarioRepositorio
from .service import UsuarioServicio
from fastapi import Depends
from typing import Annotated


def get_hasher() -> EstrategiaHash:
    return Argon2()

HasherDep = Annotated[EstrategiaHash, Depends(get_hasher)]


def get_service_dependency(session: DBSession, hasher: HasherDep):
    repo = UsuarioRepositorio(session)
    return UsuarioServicio(repo, session, hasher)

ServiceDep = Annotated[UsuarioServicio, Depends(get_service_dependency)]

