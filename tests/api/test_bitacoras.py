import pytest
from app.main import app
from app.bitacoras.dependencies import get_service_dep as get_bitacora_service
from app.bitacoras.models import Bitacora


pytestmark = pytest.mark.api


# BitacoraActualizar has no range limits, so an out-of-range rating gets past
# Pydantic and is rejected by the model's @validates (DatoInvalido -> 422).
# That's why these tests need the real service, running on fakes.

@pytest.mark.parametrize("calificacion", [
    pytest.param(0, id="below-range"),
    pytest.param(6, id="above-range"),
])
def test_actualizar_bitacora_calificacion_fuera_de_rango_422(
    client, login_as, crear_usuario, bitacora_service, bitacora_repo, session, calificacion
):
    me = login_as(crear_usuario())
    entrada = bitacora_repo.guardar(Bitacora(id_usuario=me.id, id_libro=1, calificacion=3))
    app.dependency_overrides[get_bitacora_service] = lambda: bitacora_service

    response = client.patch(f"/bitacoras/{entrada.id}", json={"calificacion": calificacion})

    assert response.status_code == 422
    assert entrada.calificacion == 3   # the validator rejected it before assignment
    assert session.commits == 0


def test_actualizar_bitacora_calificacion_valida_200(
    client, login_as, crear_usuario, bitacora_service, bitacora_repo, session
):
    me = login_as(crear_usuario())
    entrada = bitacora_repo.guardar(Bitacora(id_usuario=me.id, id_libro=1, calificacion=3))
    app.dependency_overrides[get_bitacora_service] = lambda: bitacora_service

    response = client.patch(f"/bitacoras/{entrada.id}", json={"calificacion": 5})

    assert response.status_code == 200
    assert response.json()["calificacion"] == 5
    assert session.commits == 1
