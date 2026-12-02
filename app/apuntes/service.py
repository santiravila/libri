from ..infra.database import DBSession
from ..bitacoras.service import BitacoraServicio
from ..core.exceptions import ApunteNotFound
from .models import Apunte
from .repository import ApunteRepositorio
from .schema import ApunteCrear, ApunteActualizar


class ApunteServicio:
    def __init__(
        self,
        session: DBSession,
        repo: ApunteRepositorio,
        servicio_bitacora: BitacoraServicio
    ) -> None:
        self.session = session
        self.repo = repo
        self.servicio_bitacora = servicio_bitacora

    def crear(self, id_usuario: int, payload: ApunteCrear) -> Apunte:
        self.servicio_bitacora.obtener_propia(id_bitacora=payload.id_bitacora, id_usuario=id_usuario)

        apunte = Apunte(
            id_bitacora=payload.id_bitacora,
            contenido=payload.contenido
        )

        apunte_db = self.repo.guardar(apunte)
        self.session.commit()
        return apunte_db

    def listar(self, id_usuario: int, id_bitacora: int) -> list[Apunte]:
        self.servicio_bitacora.obtener_propia(id_bitacora=id_bitacora, id_usuario=id_usuario)
        return self.repo.listar_por_bitacora(id_bitacora)

    def obtener_propio(self, id_apunte: int, id_usuario: int) -> Apunte:
        apunte = self.repo.leer_por_id(id_apunte)
        if apunte is None:
            raise ApunteNotFound(id_apunte=id_apunte)
        # propiedad vía la bitácora padre; si no es suya, enmascara como 404
        self.servicio_bitacora.obtener_propia(id_bitacora=apunte.id_bitacora, id_usuario=id_usuario)
        return apunte

    def actualizar(self, id_apunte: int, id_usuario: int, payload: ApunteActualizar) -> Apunte:
        apunte = self.obtener_propio(id_apunte=id_apunte, id_usuario=id_usuario)
        update_fields = payload.model_dump(exclude_unset=True)

        for k, v in update_fields.items():
            setattr(apunte, k, v)

        self.session.commit()
        return apunte

    def eliminar(self, id_apunte: int, id_usuario: int) -> Apunte:
        apunte = self.obtener_propio(id_apunte=id_apunte, id_usuario=id_usuario)
        self.repo.borrar(apunte)
        self.session.commit()
        return apunte
