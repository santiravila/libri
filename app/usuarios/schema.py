from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr
from .models import Rol


class UsuarioCrear(BaseModel):
    nombre: str
    email: EmailStr
    password: str


class UsuarioRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    email: EmailStr
    nombre: str
    id: int
    rol: Rol
    activo: bool
    creado_en: datetime


class UsuarioActualizar(BaseModel):
    nombre: str | None = None
    email: EmailStr | None = None
    password: str | None = None


class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str
