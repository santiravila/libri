from fastapi import APIRouter
from .schema import BitacoraRespuesta, BitacoraCrear, BitacoraActualizar
from ..sesiones.dependencies import UsuarioActual
from .dependencies import ServiceDep as ServicioBitacoraDep


router = APIRouter(
    prefix="/bitacoras",
    tags=["bitacoras"]
)


@router.post("")
def agregar_libro(
    payload: BitacoraCrear,
    service: ServicioBitacoraDep,
    actual: UsuarioActual
) -> BitacoraRespuesta:
    entrada_bitacora = service.agregar_libro(id_usuario=actual.id, payload=payload)
    return BitacoraRespuesta.model_validate(entrada_bitacora)


@router.get("")
def listar_por_usuario(
    service: ServicioBitacoraDep,
    actual: UsuarioActual
) -> list[BitacoraRespuesta]:
    entradas_usuario = service.listar(actual.id)
    return [BitacoraRespuesta.model_validate(entrada) for entrada in entradas_usuario]


@router.get("/{id_entrada}", response_model=BitacoraRespuesta)
def leer_entrada(
    id_entrada: int,
    service: ServicioBitacoraDep,
    actual: UsuarioActual
):
    entrada = service.obtener_propia(id_bitacora=id_entrada, id_usuario=actual.id)
    return entrada


@router.patch("/{id_bitacora}")
def actualizar_entrada(
    payload: BitacoraActualizar,
    id_bitacora: int,
    service: ServicioBitacoraDep,
    actual: UsuarioActual
) -> BitacoraRespuesta:
    entrada_actualizada = service.actualizar(
        id_bitacora=id_bitacora,
        id_usuario=actual.id, 
        payload=payload
    )
    return BitacoraRespuesta.model_validate(entrada_actualizada)


@router.delete("/{id_bitacora}", response_model=BitacoraRespuesta)
def eliminar_entrada(
    id_bitacora: int,
    service: ServicioBitacoraDep,
    actual: UsuarioActual
):
    entrada_eliminada = service.eliminar(id_bitacora=id_bitacora, id_usuario=actual.id)
    return entrada_eliminada