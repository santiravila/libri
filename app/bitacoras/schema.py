from pydantic import BaseModel, ConfigDict
from .models import Estado


class BitacoraCrear(BaseModel):
    id_libro: int
    estado: Estado | None = None
    calificacion: int | None = None


class BitacoraRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    id_libro: int
    id_usuario: int
    calificacion: int | None = None
    estado: Estado | None = None


class BitacoraActualizar(BaseModel):
    calificacion: int | None = None
    estado: str | None = None

