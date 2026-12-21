from .schema import (
    UsuarioCrear,
    UsuarioRespuesta,
    UsuarioActualizar,
)
from fastapi import APIRouter
from .dependencies import ServiceDep
from ..sesiones.dependencies import UsuarioActual
from ..core.exceptions import AuthZError


router = APIRouter(
    prefix="/usuarios",
    tags=["usuarios"]
)


@router.post("", response_model=UsuarioRespuesta)
def crear_usuario(
    payload: UsuarioCrear,
    servicio: ServiceDep
) -> UsuarioRespuesta:  
    usuario = servicio.crear_usuario(payload)
    return UsuarioRespuesta.model_validate(usuario)


@router.get("/me", response_model=UsuarioRespuesta)
def obtener_usuario_propio(
    servicio: ServiceDep,
    actual: UsuarioActual
):
    usuario = servicio.leer_usuario(actual.id)
    return UsuarioRespuesta.model_validate(usuario)


@router.get("/{user_id}", response_model=UsuarioRespuesta)
def leer_usuario(
    user_id: int,
    servicio: ServiceDep,
    actual: UsuarioActual
) -> UsuarioRespuesta:
    # NEVER raises UserNotFoundError in the body. It does so in the usuario_actual dependency. 
    if actual.id != user_id:
        raise AuthZError("No tiene acceso a esa cuenta")
    usuario = servicio.leer_usuario(user_id)
    return UsuarioRespuesta.model_validate(usuario)


@router.delete("/{user_id}", response_model=UsuarioRespuesta)
def eliminar_usuario(
    user_id: int,
    servicio: ServiceDep,
    actual: UsuarioActual
) -> UsuarioRespuesta:
    if actual.id != user_id:
        raise AuthZError("No puede eliminar otra cuenta")
    usuario_eliminado = servicio.eliminar_usuario(user_id)
    return UsuarioRespuesta.model_validate(usuario_eliminado)


@router.patch("/{user_id}", response_model=UsuarioRespuesta)
def actualizar_usuario(
    user_id: int,
    payload: UsuarioActualizar,
    servicio: ServiceDep,
    actual: UsuarioActual
) -> UsuarioRespuesta:
    if actual.id != user_id:
        raise AuthZError("No puede modificar otra cuenta")
    usuario_actualizado = servicio.actualizar_usuario(user_id, payload)
    return UsuarioRespuesta.model_validate(usuario_actualizado)