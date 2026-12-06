class AppError(Exception):
    default_message = "Error de aplicacion"
    status_code = 500

    def __init__(self, mensaje: str | None = None) -> None:
        self.mensaje = mensaje or self.default_message
        super().__init__(self.mensaje)


#--- CASO DE USO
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

class BitacoraNotFound(NotFoundError):
    def __init__(self, id_usuario: int | None = None) -> None:
        self.id_usuario = id_usuario
        super().__init__(f"No se encontro una bitacora para usuario con id {id_usuario}")

class ApunteNotFound(NotFoundError):
    def __init__(self, id_apunte: int | None = None) -> None:
        self.id_apunte = id_apunte
        super().__init__(f"Apunte no encontrado con id {id_apunte}")


#--- AUTENTICACION
class AuthError(AppError):
    default_message="Error de autenticacion"
    status_code = 401

class InvalidCredentialsError(AuthError):
    default_message="Credenciales invalidas"

class SesionNotFound(AuthError):
    default_message="Sesion no encontrada"


#--- AUTORIZACION
class AuthZError(AppError):
    default_message="Error de autorizacion"
    status_code = 403


#--- DOMINIO
class DomainError(AppError):
    default_message="Uso inadecuado"
    status_code = 409

class ConflictoLibro(DomainError):
    def __init__(self, id_libro: int | None = None) -> None:
        self.id_libro = id_libro
        super().__init__(f"Ya existe un libro con id {id_libro} guardado en la bitacora")

class EmailYaRegistrado(DomainError):
    default_message = "Ya existe una cuenta con ese email"

class ISBNYaRegistrado(DomainError):
    default_message = "Ya existe un libro publico con ese ISBN"


#--- VALIDACION
class DatoInvalido(AppError):
    default_message = "Dato invalido"
    status_code = 422
