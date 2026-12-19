import pytest
from tests.fakes import LibroFakeService, BitacoraFakeRepo
from app.bitacoras.service import BitacoraServicio


@pytest.fixture
def libros():
    return LibroFakeService()

@pytest.fixture
def bitacora_repo():
    return BitacoraFakeRepo()

@pytest.fixture
def bitacora_service(session, bitacora_repo, libros):
    return BitacoraServicio(session=session, repo=bitacora_repo, servicio_libros=libros)