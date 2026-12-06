from ..infra.database import TimestampMixin, Base
from ..core.exceptions import DatoInvalido
from sqlalchemy.orm import Mapped, mapped_column, validates
from sqlalchemy import Text, CheckConstraint, ForeignKey
from datetime import datetime

class Apunte(TimestampMixin, Base):
    __tablename__ = "apuntes"

    id: Mapped[int] = mapped_column(primary_key=True)
    contenido: Mapped[str] = mapped_column(Text)
    eliminado_en: Mapped[datetime | None] = mapped_column(default=None)

    id_bitacora: Mapped[int] = mapped_column(ForeignKey("bitacoras.id"))

    __table_args__ = (
        CheckConstraint("length(trim(contenido)) > 0", name="ck_contenido_no_vacio"),
    )

    @validates("contenido")
    def _validar_contenido(self, key, valor):
        if valor is not None and not valor.strip():
            raise DatoInvalido("El apunte no puede estar vacio")
        return valor
