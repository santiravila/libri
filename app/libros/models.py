from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Enum, VARCHAR, true, text, Integer, Index, ForeignKey, CheckConstraint
import enum
from ..infra.database import Base, TimestampMixin


class Tipo(str, enum.Enum):
    PUBLICO = "publico"
    PRIVADO = "privado"


class Genero(str, enum.Enum):
    ROMANCE = "romance"
    FICCION = "ficcion"
    CIENCIA_FICCION = "ciencia_ficcion"
    MISTERIO = "misterio"
    CLASICO = "clasico"
    CONTEMPORANEO = "contemporaneo"
    JUVENIL = "juvenil"
    NO_FICCION = "no_ficcion"


class Libro(TimestampMixin, Base):
    __tablename__ = "libros"

    id: Mapped[int] = mapped_column(primary_key=True)
    isbn: Mapped[str | None] = mapped_column()
    titulo: Mapped[str] = mapped_column(VARCHAR(300))
    genero: Mapped[Genero] = mapped_column(
        Enum(
            Genero,
            name="genero_libro",
            native_enum=False, #dont understand
            create_constraint=True, #dont understand
            values_callable=lambda e: [m.value for m in e], #dont understand
        )
    )
    tipo: Mapped[Tipo | None] = mapped_column(
        Enum(
            Tipo,
            name="tipo_libro",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda e: [m.value for m in e]
        ),
        default=Tipo.PRIVADO,
        server_default=Tipo.PRIVADO.value
    )
    activo: Mapped[bool] = mapped_column(default=True, server_default=true())
    num_paginas: Mapped[int | None] = mapped_column(Integer)
    version_fila: Mapped[int] = mapped_column(default=1, server_default="1") 

    # crea indice para isbn cuando tipo de libro es publico y ademas impone que sea unico
    __table_args__ = (
        Index(
            "idx_unico_isbn_publico",
            "isbn",
            unique=True,
            postgresql_where=(tipo == "publico")
        ),
        CheckConstraint(
            text("tipo = 'privado' OR isbn IS NOT NULL"),
            name="CK_non_null_tipo_publico", 
        )
    )

    __mapper_args__ = {"version_id_col": version_fila} # locking optimista

    id_creador: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))