from fastapi import APIRouter
from ..libros.schema import LibroCrear, LibroActualizar, LibroRespuesta
from ..libros.dependencies import ServiceDep as LibroServiceDep
from ..libros.models import Tipo
from ..usuarios.schema import UsuarioRespuesta
from ..usuarios.dependencies import ServiceDep as UsuarioServiceDep
from ..sesiones.dependencies import UsuarioAdmin


router = APIRouter(
    prefix="/admin",
    tags=["admin"]
)

@router.post("", response_model=LibroRespuesta)
def crear_libro_publico(
    payload: LibroCrear,
    libro_service: LibroServiceDep,
    admin: UsuarioAdmin
):
    libro = libro_service.crear_libro(payload=payload, id_creador=admin.id, tipo=Tipo.PUBLICO)
    return libro


@router.post("/usuarios/{id_usuario}/promover", response_model=UsuarioRespuesta)
def promover_usuario(
    id_usuario: int,
    usuario_service: UsuarioServiceDep,
    admin: UsuarioAdmin
):
    return usuario_service.promover_a_admin(id_usuario)
