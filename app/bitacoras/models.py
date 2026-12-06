from ..infra.database import TimestampMixin, Base
from ..core.exceptions import DatoInvalido
from sqlalchemy.orm import Mapped, mapped_column, validates
from sqlalchemy import Enum, CheckConstraint, ForeignKey, SMALLINT, Index, text
from enum import StrEnum
from datetime import datetime


class Estado(StrEnum):
    QUIERO_LEER="quiero_leer"
    LEYENDO="leyendo"
    TERMINADO="terminado"


class Bitacora(TimestampMixin, Base):
    __tablename__ = "bitacoras"

    id: Mapped[int] = mapped_column(primary_key=True)
    estado: Mapped[Estado | None] = mapped_column(
        Enum(
            Estado,
            native_enum=False,
            create_constraint=True,
            values_callable=lambda e: [m.value for m in e]
        )
    )
    eliminado_en: Mapped[datetime | None] = mapped_column(default=None)
    calificacion: Mapped[int | None] = mapped_column(SMALLINT)
    version_fila: Mapped[int] = mapped_column(default=1, server_default="1")

    __mapper_args__ = {"version_id_col": version_fila} 
    
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    id_libro: Mapped[int] = mapped_column(ForeignKey("libros.id"))

    __table_args__ = (
        Index(
            "idx_usuario_libro_eliminado_null",
            "id_usuario",
            "id_libro",
            unique=True,
            postgresql_where=text("eliminado_en IS NULL")
        ),
        CheckConstraint("calificacion BETWEEN 1 AND 5", name="ck_calification_range")
    )

    @validates("calificacion")
    def _validar_calificacion(self, key, valor):
        if valor is not None and not (1 <= valor <= 5):
            raise DatoInvalido("La calificacion debe estar entre 1 y 5")
        return valor
