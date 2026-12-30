import pytest
from app.main import app
from app.apuntes.dependencies import get_service_dep as get_apunte_service
from app.apuntes.service import ApunteServicio
from app.bitacoras.models import Bitacora
from tests.fakes import ApunteFakeRepo


pytestmark = pytest.mark.api



@pytest.fixture
def apunte_repo():
    return ApunteFakeRepo()


@pytest.fixture
def apuntes_override(session, apunte_repo, bitacora_service):
    """Real ApunteServicio on fakes, installed in place of the real dependency."""
    servicio = ApunteServicio(session=session, repo=apunte_repo, servicio_bitacora=bitacora_service)
    app.dependency_overrides[get_apunte_service] = lambda: servicio
    return servicio


# ApunteCrear strips whitespace and requires min_length=1, so Pydantic rejects
# empty content before the service runs. The override is there for the success
# path, and so that if validation ever stopped catching it, the fake would get
# the call instead of the (unusable) database.

@pytest.mark.parametrize("contenido", [
    pytest.param("", id="empty"),
    pytest.param("   ", id="only-spaces"),
])
def test_crear_apunte_contenido_vacio_422(
    client, login_as, crear_usuario, bitacora_repo, apunte_repo, apuntes_override, contenido
):
    me = login_as(crear_usuario())
    entrada = bitacora_repo.guardar(Bitacora(id_usuario=me.id, id_libro=1))

    response = client.post("/apuntes", json={"id_bitacora": entrada.id, "contenido": contenido})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "contenido"]
    assert apunte_repo.apuntes == []


def test_crear_apunte_contenido_valido_200(
    client, login_as, crear_usuario, bitacora_repo, apunte_repo, apuntes_override, session
):
    me = login_as(crear_usuario())
    entrada = bitacora_repo.guardar(Bitacora(id_usuario=me.id, id_libro=1))

    response = client.post("/apuntes", json={"id_bitacora": entrada.id, "contenido": "  una idea  "})

    assert response.status_code == 200
    assert response.json()["contenido"] == "una idea"   # the schema strips surrounding whitespace
    assert len(apunte_repo.apuntes) == 1
    assert session.commits == 1
