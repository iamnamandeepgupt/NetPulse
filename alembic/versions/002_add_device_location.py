"""Add optional device location."""

from alembic import op
import sqlalchemy as sa

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("devices", sa.Column("location", sa.String(255), nullable=True))


def downgrade():
    op.drop_column("devices", "location")