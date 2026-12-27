import pytest
from app.core.exceptions import InvalidCredentialsError, EmailYaRegistrado
from app.usuarios.schema import UsuarioLogin, UsuarioCrear, UsuarioActualizar


pytestmark = pytest.mark.unit


def test_autenticar_same_error_message(usuario_service, crear_usuario):
    crear_usuario(email="activo@test.com", password="secreto", activo=True)
    crear_usuario(email="inactivo@test.com", password="secreto", activo=False)

    attempts = [
        UsuarioLogin(email="nadie@test.com", password="secreto"),      # unknown email
        UsuarioLogin(email="activo@test.com", password="incorrecta"),  # wrong password
        UsuarioLogin(email="inactivo@test.com", password="secreto"),   # inactive user
    ]

    mensajes = []
    for attempt in attempts:
        with pytest.raises(InvalidCredentialsError) as exc_info:
            usuario_service.autenticar(attempt)
        mensajes.append(exc_info.value.mensaje)

    assert len(set(mensajes)) == 1


def test_autenticar_valid_login(usuario_service, crear_usuario):
    usr = crear_usuario(password="pass")
    usr_login = UsuarioLogin(email=usr.email, password="pass")
    user = usuario_service.autenticar(usr_login)
    assert user.id == usr.id


def test_crear_usuario_unique_email_violation_raises(usuario_service, crear_usuario, session):
    usr1 = crear_usuario(email="santi@test.com", password="contra")
    with pytest.raises(EmailYaRegistrado):
        usuario_service.crear_usuario(UsuarioCrear(nombre=usr1.nombre, email=usr1.email, password="contra"))

    assert session.rollbacks == 1
    assert session.commits == 0
    

def test_crear_usuario_password_stored_as_hash(usuario_service, hasher, session):
    usr = usuario_service.crear_usuario(UsuarioCrear(nombre="name", email="email@test.com", password="pass"))
    assert usr.password_hash == hasher.hash("pass")

    assert session.commits == 1


def test_actualizar_usuario_valid_passes_authentication(usuario_service, crear_usuario):
    usr = crear_usuario(email="email@test.com", password="old")
    usuario_service.actualizar_usuario(user_id=usr.id, payload=UsuarioActualizar(password="new"))
    assert usuario_service.autenticar(UsuarioLogin(email=usr.email, password="new"))
    with pytest.raises(InvalidCredentialsError):
        usuario_service.autenticar(UsuarioLogin(email=usr.email, password="old"))