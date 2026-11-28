class AppError(Exception):
    default_message = "Error de aplicacion"
    status_code = 500  # cada familia lo sobreescribe; un handler único lo lee

    def __init__(self, mensaje: str | None = None) -> None:
        self.mensaje = mensaje or self.default_message
        super().__init__(self.mensaje)


#---
class NotFoundError(AppError):
    default_message = "Recurso no encontrado"
    status_code = 404


class UserNotFoundError(NotFoundError):
    def __init__(self, id_usuario: int | None = None) -> None:
        msg = f"Usuario no encontrado con id {id_usuario}" if id_usuario else "Usuario no encontrado"
        super().__init__(mensaje=msg)


class BookNotFound(NotFoundError):
    def __init__(self, id_libro:  int | None = None) -> None:
        self.id_libro = id_libro
        super().__init__(f"Libro no encontrado con id {id_libro}")

#---
class AuthError(AppError):
    default_message="Error de autenticacion"
    status_code = 401


class InvalidCredentialsError(AuthError):
    default_message="Credenciales invalidas"


class SesionNotFound(AuthError):
    default_message="Sesion no encontrada"
