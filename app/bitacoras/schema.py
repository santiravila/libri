from pydantic import BaseModel, ConfigDict, Field
from .models import Estado


class BitacoraCrear(BaseModel):
    id_libro: int
    estado: Estado | None = None
    calificacion: int | None = Field(default=None, ge=1, le=5)


class BitacoraRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    id_libro: int
    id_usuario: int
    calificacion: int | None = None
    estado: Estado | None = None


class BitacoraActualizar(BaseModel):
    calificacion: int | None = None
    estado: Estado | None = None

