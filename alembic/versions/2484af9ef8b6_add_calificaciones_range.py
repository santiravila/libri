"""add calificaciones range

Revision ID: 2484af9ef8b6
Revises: f7f45c491908
Create Date: 2026-12-01 10:20:45.014721

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2484af9ef8b6'
down_revision: Union[str, Sequence[str], None] = 'f7f45c491908'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Alembic no autogenera CHECK constraints: se escribe a mano.
    op.create_check_constraint(
        "ck_calification_range",
        "bitacoras",
        "calificacion BETWEEN 1 AND 5",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_calification_range", "bitacoras", type_="check")
