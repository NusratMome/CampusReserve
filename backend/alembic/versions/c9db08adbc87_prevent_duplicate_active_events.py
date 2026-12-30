"""Prevent duplicate active events

Revision ID: c9db08adbc87
Revises: 39ccd17d7a50
Create Date: 2026-12-27 23:11:32.561872

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c9db08adbc87'
down_revision: Union[str, Sequence[str], None] = '39ccd17d7a50'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "uq_events_active_organizer_title_start",
        "events",
        [
            "organizer_id",
            sa.text("lower(title)"),
            "start_time"
        ],
        unique=True,
        postgresql_where=sa.text(
            "status IN ('draft', 'published')"
        )
    )


def downgrade() -> None:
    op.drop_index(
        "uq_events_active_organizer_title_start",
        table_name="events"
    )
