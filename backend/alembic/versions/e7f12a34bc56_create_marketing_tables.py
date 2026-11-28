"""create marketing tables (leads, assessments, challenge_results, gamification, redirect_clicks, share_cards)

Revision ID: e7f12a34bc56
Revises: d4be485e33d2
Create Date: 2026-11-28 22:15:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'e7f12a34bc56'
down_revision: Union[str, Sequence[str], None] = 'd4be485e33d2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add is_demo to events if not present
    try:
        op.add_column('events', sa.Column('is_demo', sa.Boolean(), server_default='false', nullable=False))
    except Exception:
        pass

    # 2. leads table
    op.create_table(
        'leads',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=True),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=50), nullable=True),
        sa.Column('role', sa.String(length=50), nullable=True),
        sa.Column('college', sa.String(length=255), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('consent', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('consent_version', sa.String(length=50), nullable=False),
        sa.Column('lead_score', sa.Integer(), server_default='0', nullable=False),
        sa.Column('temperature', sa.String(length=20), server_default='cold', nullable=False),
        sa.Column('is_institution', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('utm_source', sa.String(length=100), server_default='chatbot', nullable=False),
        sa.Column('utm_medium', sa.String(length=100), server_default='widget', nullable=False),
        sa.Column('utm_campaign', sa.String(length=100), nullable=True),
        sa.Column('utm_content', sa.String(length=100), nullable=True),
        sa.Column('is_demo', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['sessions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_leads_session_id'), 'leads', ['session_id'], unique=False)
    op.create_index(op.f('ix_leads_email'), 'leads', ['email'], unique=False)

    # 3. assessments table
    op.create_table(
        'assessments',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=False),
        sa.Column('path', sa.String(length=50), server_default='job', nullable=False),
        sa.Column('score', sa.Integer(), nullable=False),
        sa.Column('weakest_area', sa.String(length=50), nullable=True),
        sa.Column('strengths_json', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('improvements_json', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('answers_json', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('is_demo', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_assessments_session_id'), 'assessments', ['session_id'], unique=False)

    # 4. challenge_results table
    op.create_table(
        'challenge_results',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=False),
        sa.Column('challenge_type', sa.String(length=50), nullable=False),
        sa.Column('question_id', sa.String(length=50), nullable=True),
        sa.Column('user_answer', sa.Text(), nullable=True),
        sa.Column('is_correct', sa.Boolean(), nullable=True),
        sa.Column('score', sa.Integer(), server_default='0', nullable=False),
        sa.Column('feedback', sa.Text(), nullable=True),
        sa.Column('is_demo', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_challenge_results_session_id'), 'challenge_results', ['session_id'], unique=False)

    # 5. gamification table
    op.create_table(
        'gamification',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=False),
        sa.Column('points', sa.Integer(), server_default='0', nullable=False),
        sa.Column('streak_days', sa.Integer(), server_default='1', nullable=False),
        sa.Column('last_active_date', sa.String(length=10), nullable=True),
        sa.Column('badges_json', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('session_id')
    )

    # 6. redirect_clicks table
    op.create_table(
        'redirect_clicks',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('cta_id', sa.String(length=100), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=True),
        sa.Column('destination_url', sa.String(length=500), nullable=False),
        sa.Column('variant', sa.String(length=10), server_default='A', nullable=False),
        sa.Column('path', sa.String(length=50), nullable=True),
        sa.Column('product', sa.String(length=50), nullable=True),
        sa.Column('stage', sa.String(length=50), nullable=True),
        sa.Column('utm_source', sa.String(length=100), server_default='chatbot', nullable=False),
        sa.Column('utm_medium', sa.String(length=100), server_default='widget', nullable=False),
        sa.Column('utm_campaign', sa.String(length=100), nullable=True),
        sa.Column('utm_content', sa.String(length=100), nullable=True),
        sa.Column('is_demo', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_redirect_clicks_cta_id'), 'redirect_clicks', ['cta_id'], unique=False)
    op.create_index(op.f('ix_redirect_clicks_session_id'), 'redirect_clicks', ['session_id'], unique=False)

    # 7. share_cards table
    op.create_table(
        'share_cards',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=True),
        sa.Column('nickname', sa.String(length=100), nullable=False),
        sa.Column('score', sa.Integer(), nullable=True),
        sa.Column('badge', sa.String(length=100), nullable=True),
        sa.Column('invite_code', sa.String(length=50), nullable=False),
        sa.Column('card_path', sa.String(length=255), nullable=True),
        sa.Column('is_demo', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('invite_code')
    )
    op.create_index(op.f('ix_share_cards_session_id'), 'share_cards', ['session_id'], unique=False)


def downgrade() -> None:
    op.drop_table('share_cards')
    op.drop_table('redirect_clicks')
    op.drop_table('gamification')
    op.drop_table('challenge_results')
    op.drop_table('assessments')
    op.drop_table('leads')
    try:
        op.drop_column('events', 'is_demo')
    except Exception:
        pass
