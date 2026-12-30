from app.apuntes.models import Apunte
from app.apuntes.repository import ApunteRepositorio
from datetime import datetime
import pytest


pytestmark = pytest.mark.persistence


def test_guardar_happy_path(db_session, bitacora_create):
    # arrange
    bitacora = bitacora_create()
    apunte = Apunte(contenido="valid_content", id_bitacora=bitacora.id)
    repo = ApunteRepositorio(session=db_session)

    # act
    saved_apunte = repo.guardar(apunte)

    # assert: only what the database fills in (a fake repo could fake the rest)
    assert saved_apunte.id is not None          # assigned by the primary key sequence
    assert saved_apunte.creado_en is not None   # server_default=func.now()


def test_listings_exclude_soft_deleted_rows(db_session, bitacora_create):
    bitacora = bitacora_create()
    existing_apunte = Apunte(contenido="valid_content", id_bitacora=bitacora.id)
    soft_deleted_apunte = Apunte(contenido="valid_content", id_bitacora=bitacora.id, eliminado_en=datetime.now())

    repo = ApunteRepositorio(session=db_session)
    saved_apunte = repo.guardar(existing_apunte)
    repo.guardar(soft_deleted_apunte)

    apuntes = repo.listar_por_bitacora(id_bitacora=bitacora.id)

    assert len(apuntes) == 1
    assert apuntes[-1].id == saved_apunte.id