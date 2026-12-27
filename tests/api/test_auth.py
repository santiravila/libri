import pytest
from app.main import app
from app.sesiones.dependencies import get_service_dependency as get_sesion_service
from app.usuarios.dependencies import get_service_dependency as get_usuario_service
from tests.fakes import SesionServicioFake

pytestmark = [
    pytest.mark.api,
    pytest.mark.auth,
]

@pytest.fixture
def sesiones():
    return SesionServicioFake()

@pytest.fixture
def client_auth(client, sesiones, usuario_service):
    app.dependency_overrides[get_sesion_service] = lambda: sesiones
    app.dependency_overrides[get_usuario_service] = lambda: usuario_service
    return client


@pytest.mark.parametrize(
    "headers",
    [
        pytest.param({},                                id="no-header"),
        pytest.param({"Authorization": "Token abc"},    id="scheme-without-bearer"),
        pytest.param({"Authorization": "Bearer"},       id="bearer-without-token"),
        pytest.param({"Authorization": "Bearer xyz"},   id="unknown-token")
    ]    
)
def test_auth_invalid_credentials_401(client_auth, headers):
    # user creation is innecessary. Invalid headers do not reach try-except
    # where user/session services are used 
    response = client_auth.get("/usuarios/1", headers=headers)
    assert response.status_code == 401


def test_auth_valid_active_user_passes(crear_usuario, client_auth, sesiones):
    # crear usuario active=True
    user = crear_usuario(activo=True)

    sesiones.tokens["token-ok"] = user.id
    
    response = client_auth.get(
        url=f"/usuarios/{user.id}", 
        headers={"Authorization": f"Bearer token-ok"}
    )
    # assert 200
    assert response.status_code == 200
    assert response.json()["id"] == user.id


def test_auth_valid_user_inactive_401(crear_usuario, sesiones, client_auth):
    user = crear_usuario(activo=False)

    sesiones.tokens["token-ok"] = user.id
    
    response = client_auth.get(
        url=f"/usuarios/{user.id}", 
        headers={"Authorization": f"Bearer token-ok"}   
    )
    assert response.status_code == 401


def test_auth_non_existent_user_token_401(sesiones, client_auth):
    """valid token belonging to a non-existent user"""
    sesiones.tokens["orphaned-token"] = 999

    response = client_auth.get(url="/usuarios/999", headers={"Authorization": "Bearer orphaned-token"})

    assert response.status_code == 401

