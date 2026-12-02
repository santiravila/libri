from pydantic import BaseModel, ConfigDict, Field


class ApunteCrear(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    id_bitacora: int
    contenido: str = Field(min_length=1)


class ApunteRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    id_bitacora: int
    contenido: str


class ApunteActualizar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    contenido: str | None = Field(default=None, min_length=1)
