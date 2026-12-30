import pytest
from app.bitacoras.schema import BitacoraCrear
from app.core.exceptions import BookNotFound, ConflictoLibro, BitacoraNotFound
from app.bitacoras.models import Bitacora


pytestmark = pytest.mark.unit



def test_agregar_libro_adding_non_visible_book_raises(session, bitacora_service, libros):
    libros.visibles = {(3,3)}
    with pytest.raises(BookNotFound):
        bitacora_service.agregar_libro(id_usuario=1, payload=BitacoraCrear(id_libro=3))

    assert session.commits == 0


def test_agregar_libro_adding_repeated_book_raises(bitacora_service, libros, bitacora_repo, session):
    libros.visibles = {(3,1)}
    bitacora_repo.guardar(Bitacora(id_usuario=1, id_libro=3))
    with pytest.raises(ConflictoLibro):
        bitacora_service.agregar_libro(id_usuario=1, payload=BitacoraCrear(id_libro=3))

    assert session.commits == 0


def test_agregar_libro_success(bitacora_service, libros, bitacora_repo, session):
    libros.visibles = {(1,1)}
    entry = bitacora_service.agregar_libro(id_usuario=1, payload=BitacoraCrear(id_libro=1))
    assert entry.id_usuario == 1
    assert entry.id_libro == 1
    assert bitacora_repo.leer_por_id(id_bitacora=entry.id) is not None
    assert session.commits == 1


def test_obtener_propia_getting_another_users_entry_raises(bitacora_service, bitacora_repo):
    entrada = bitacora_repo.guardar(Bitacora(id_usuario=1, id_libro=1))
    with pytest.raises(BitacoraNotFound):
        bitacora_service.obtener_propia(id_bitacora=entrada.id, id_usuario=2)


def test_obtener_propia_success(bitacora_service, bitacora_repo):
    saved_entry = bitacora_repo.guardar(Bitacora(id_usuario=1, id_libro=1))
    
    matching_entry = bitacora_service.obtener_propia(id_bitacora=saved_entry.id, id_usuario=1)
    assert matching_entry.id == saved_entry.id