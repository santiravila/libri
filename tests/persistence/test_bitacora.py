import pytest
from app.bitacoras.models import Bitacora
from app.bitacoras.repository import BitacoraRepositorio
from sqlalchemy.exc import IntegrityError
from datetime import datetime


pytestmark = pytest.mark.persistence


def test_guardar_happy_path(db_session, user_create, book_create):
    # arrange
    user = user_create()
    book = book_create(id_creador=user.id)
    bitacora_entry = Bitacora(id_usuario=user.id, id_libro=book.id)
    repo = BitacoraRepositorio(session=db_session)
    
    # act
    saved_entry = repo.guardar(bitacora=bitacora_entry)

    # assert
    assert saved_entry.id_usuario == user.id
    assert saved_entry.id_libro == book.id


def test_guardar_repeated_book_violates_partial_unique_index(db_session, user_create, book_create):
    # arrange
    user = user_create()
    book = book_create(id_creador=user.id)

    bitacora_entry = Bitacora(id_usuario=user.id, id_libro=book.id)
    bitacora_entry_repeated = Bitacora(id_usuario=user.id, id_libro=book.id)

    db_session.add(bitacora_entry)
    db_session.flush()
    repo = BitacoraRepositorio(session=db_session)

    # act and assert
    with pytest.raises(IntegrityError) as exc:
        repo.guardar(bitacora=bitacora_entry_repeated)
    assert exc.value.orig.diag.constraint_name == "idx_usuario_libro_eliminado_null"


def test_guardar_repeated_book_after_soft_delete_allowed(db_session, user_create, book_create):
    # arrange
    user = user_create()
    book = book_create(id_creador=user.id)

    bitacora_entry = Bitacora(id_usuario=user.id, id_libro=book.id, eliminado_en=datetime.now())
    bitacora_entry_repeated = Bitacora(id_usuario=user.id, id_libro=book.id)

    db_session.add(bitacora_entry)
    db_session.flush()
    repo = BitacoraRepositorio(session=db_session)

    # act
    saved_repeated_entry = repo.guardar(bitacora=bitacora_entry_repeated)

    assert saved_repeated_entry is not None


def test_listing_excludes_soft_deleted_rows(db_session, user_create, book_create):
    user = user_create()
    book_A = book_create(id_creador=user.id)
    book_B = book_create(id_creador=user.id)

    existing_entry = Bitacora(id_usuario=user.id, id_libro=book_A.id)
    soft_deleted_entry = Bitacora(id_usuario=user.id, id_libro=book_B.id, eliminado_en=datetime.now())

    repo = BitacoraRepositorio(session=db_session)
    saved_existing_entry = repo.guardar(existing_entry)
    repo.guardar(soft_deleted_entry)

    entries = repo.listar_por_usuario(id_usuario=user.id)
    
    assert len(entries) == 1
    assert entries[-1].id == saved_existing_entry.id
    