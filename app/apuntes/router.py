from fastapi import APIRouter
from .schema import ApunteCrear, ApunteActualizar, ApunteRespuesta
from ..sesiones.dependencies import UsuarioActual
from .dependencies import ServiceDep as ServicioApunteDep


router = APIRouter(
    prefix="/apuntes",
    tags=["apuntes"]
)


@router.post("")
def crear_apunte(
    payload: ApunteCrear,
    service: ServicioApunteDep,
    actual: UsuarioActual
) -> ApunteRespuesta:
    apunte = service.crear(id_usuario=actual.id, payload=payload)
    return ApunteRespuesta.model_validate(apunte)


@router.get("")
def listar_apuntes(
    id_bitacora: int,
    service: ServicioApunteDep,
    actual: UsuarioActual
) -> list[ApunteRespuesta]:
    apuntes = service.listar(id_usuario=actual.id, id_bitacora=id_bitacora)
    return [ApunteRespuesta.model_validate(apunte) for apunte in apuntes]


@router.get("/{id_apunte}", response_model=ApunteRespuesta)
def leer_apunte(
    id_apunte: int,
    service: ServicioApunteDep,
    actual: UsuarioActual
):
    return service.obtener_propio(id_apunte=id_apunte, id_usuario=actual.id)


@router.patch("/{id_apunte}")
def actualizar_apunte(
    id_apunte: int,
    payload: ApunteActualizar,
    service: ServicioApunteDep,
    actual: UsuarioActual
) -> ApunteRespuesta:
    apunte_actualizado = service.actualizar(
        id_apunte=id_apunte,
        id_usuario=actual.id,
        payload=payload
    )
    return ApunteRespuesta.model_validate(apunte_actualizado)


@router.delete("/{id_apunte}", response_model=ApunteRespuesta)
def eliminar_apunte(
    id_apunte: int,
    service: ServicioApunteDep,
    actual: UsuarioActual
):
    return service.eliminar(id_apunte=id_apunte, id_usuario=actual.id)
