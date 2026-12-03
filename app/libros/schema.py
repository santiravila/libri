from pydantic import BaseModel, ConfigDict
from .models import Genero, Tipo
from datetime import datetime


class LibroCrear(BaseModel):
    titulo: str
    genero: Genero | None = None
    isbn: str | None = None 
    num_paginas: int | None = None


class LibroActualizar(BaseModel):
    titulo: str | None = None
    genero: Genero | None = None
    num_paginas: int | None = None


class LibroRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str
    genero: Genero | None = None
    isbn: str | None = None
    num_paginas: int | None = None
    activo: bool
    creado_en: datetime
    tipo: Tipo
    