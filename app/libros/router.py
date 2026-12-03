from fastapi import APIRouter, Depends
from .schema import LibroCrear, LibroRespuesta, LibroActualizar
from .dependencies import ServiceDep
from ..sesiones.dependencies import UsuarioActual, usuario_actual



router = APIRouter(
    prefix="/libros",
    tags=["libros"],
    dependencies=[Depends(usuario_actual)]
)

@router.post("", response_model=LibroRespuesta)
def crear_libro(
    payload: LibroCrear,
    service: ServiceDep,
    actual: UsuarioActual
) -> LibroRespuesta:
    libro = service.crear_libro(payload, actual.id)
    return LibroRespuesta.model_validate(libro)


@router.get("/buscar", response_model=list[LibroRespuesta])
def buscar_libros(
    q: str,
    service: ServiceDep,
    actual: UsuarioActual
) -> list[LibroRespuesta]:
    libros = service.buscar_disponibles(actual.id, q)
    return [LibroRespuesta.model_validate(libro) for libro in libros]


@router.get("/{id_libro}", response_model=LibroRespuesta)
def leer_libro(
    id_libro: int,
    service: ServiceDep,
    actual: UsuarioActual
) -> LibroRespuesta:
    libro = service.obtener_libro(id_libro, actual.id)
    return LibroRespuesta.model_validate(libro)


@router.get("", response_model=list[LibroRespuesta])
def obtener_libros_actual(
    service: ServiceDep,
    actual: UsuarioActual
) -> list[LibroRespuesta]:
    libros = service.obtener_libros_usuario(actual.id)
    return [LibroRespuesta.model_validate(libro) for libro in libros]


@router.patch("/{id_libro}", response_model=LibroRespuesta)
def actualizar_libro(
    id_libro: int,
    payload: LibroActualizar,
    service: ServiceDep,
    actual: UsuarioActual
) -> LibroRespuesta:
    libro = service.actualizar_libro(id_libro, payload, actual.id)
    return LibroRespuesta.model_validate(libro)


@router.delete("/{id_libro}", response_model=LibroRespuesta)
def eliminar_libro(
    id_libro: int,
    service: ServiceDep,
    actual: UsuarioActual
) -> LibroRespuesta:
    libro = service.eliminar_libro(id_libro, actual.id)
    return LibroRespuesta.model_validate(libro)