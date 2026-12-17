"""Backfill tracking flags and lead category on existing installations."""
from alembic import op
import sqlalchemy as sa

revision = "f18bc039a201"
down_revision = "e7f12a34bc56"
tables = ("assessments", "challenge_results", "events", "leads",
          "redirect_clicks", "sessions", "share_cards")


def upgrade():
    inspector = sa.inspect(op.get_bind())
    for table in tables:
        if not any(c["name"] == "is_test" for c in inspector.get_columns(table)):
            op.add_column(table, sa.Column("is_test", sa.Boolean(), nullable=False, server_default=sa.false()))
    if not any(c["name"] == "lead_type" for c in inspector.get_columns("leads")):
        op.add_column("leads", sa.Column("lead_type", sa.String(50), nullable=False, server_default="standard"))


def downgrade():
    op.drop_column("leads", "lead_type")
    for table in tables:
        op.drop_column(table, "is_test")
