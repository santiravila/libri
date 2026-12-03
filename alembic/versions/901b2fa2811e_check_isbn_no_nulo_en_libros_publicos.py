"""check isbn no nulo en libros publicos

Revision ID: 901b2fa2811e
Revises: ee8352ddc92a
Create Date: 2026-12-03 13:37:04.821188

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '901b2fa2811e'
down_revision: Union[str, Sequence[str], None] = 'ee8352ddc92a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_check_constraint(
        "CK_non_null_tipo_publico",
        "libros",
        "tipo = 'privado' OR isbn IS NOT NULL",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("CK_non_null_tipo_publico", "libros", type_="check")
