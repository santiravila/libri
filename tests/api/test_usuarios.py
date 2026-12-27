import pytest
from app.main import app
from app.usuarios.dependencies import get_service_dependency as user_service_dependency
from app.sesiones.dependencies import usuario_actual

pytestmark = pytest.mark.api


USER_PUBLIC_FIELDS = {"id", "nombre", "email", "rol", "activo", "creado_en"}


def test_crear_usuario_malformed_email_raises_422(client):
    usr_payload = {"nombre":"santi", "email":"santi@", "password":"pass"}

    response = client.post("/usuarios", json=usr_payload)    
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "email"]


def test_crear_usuario_correct_payload_succeeds(client, usuario_service):
    usr_payload = {"nombre":"santi", "email":"santi@gmail.com", "password":"pass"}
    app.dependency_overrides[user_service_dependency] = lambda: usuario_service

    response = client.post("/usuarios", json=usr_payload)

    assert response.status_code == 200
    assert set(response.json()) == USER_PUBLIC_FIELDS
    assert "password_hash" not in response.json()


# ownership: get/patch/delete someone elses user responds status code 403
def test_leer_usuario_ownership_violation_403(client, crear_usuario, login_as):
    me = login_as(crear_usuario(email="me@test.com"))
    other =  crear_usuario()

    response = client.get(f"/usuarios/{other.id}")

    assert response.status_code == 403


def test_eliminar_usuario_ownership_violation_403(client, crear_usuario, login_as):
    me = login_as(crear_usuario(email="me@test.com"))
    other =  crear_usuario()

    response = client.delete(f"/usuarios/{other.id}")

    assert response.status_code == 403


def test_actualizar_usuario_ownership_violation_403(client, crear_usuario, login_as):
    me = login_as(crear_usuario(email="me@test.com"))
    other =  crear_usuario()

    response = client.patch(f"/usuarios/{other.id}", json={})

    assert response.status_code == 403


def test_leer_usuario_correct_succeeds(client, crear_usuario, login_as):
    me = login_as(crear_usuario(email="me@test.com"))
    response = client.get(f"/usuarios/{me.id}")

    assert response.status_code == 200
    assert set(response.json()) == USER_PUBLIC_FIELDS
    assert response.json()["id"] == me.id


def test_eliminar_usuario_correct_succeeds(client, crear_usuario, login_as):
    me = login_as(crear_usuario(email="me@test.com"))
    response = client.delete(f"/usuarios/{me.id}")

    assert response.status_code == 200
    assert response.json()["id"] == me.id
    assert set(response.json()) == USER_PUBLIC_FIELDS
    assert response.json()["activo"] == False


def test_actualizar_usuario_correct_succeeds(client, crear_usuario, login_as):
    me = login_as(crear_usuario(email="me@test.com"))
    response = client.patch(url=f"/usuarios/{me.id}", json={"nombre": "new"})

    assert response.status_code == 200
    assert response.json()["id"] == me.id
    assert set(response.json()) == USER_PUBLIC_FIELDS
    assert response.json()["nombre"] == "new"


def test_eliminar_usuario_nonexistent_id_403(client, crear_usuario, login_as):
    login_as(crear_usuario(email="me@test.com"))

    response = client.delete("/usuarios/999")

    assert response.status_code == 403 # not 404 to avoid revealing what exists


def test_obtener_usuario_propio_succeeds(login_as, crear_usuario, client):
    user = login_as(crear_usuario())

    response = client.get("/usuarios/me")

    assert response.status_code == 200
    assert set(response.json()) == USER_PUBLIC_FIELDS
    assert response.json()["id"] == user.id