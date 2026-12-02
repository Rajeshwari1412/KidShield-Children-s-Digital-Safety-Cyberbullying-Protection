"""universal_safety_platform

Revision ID: d4a9b2e17c03
Revises: c8d5fe5f2860
Create Date: 2026-12-02 23:18:00.000000
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "d4a9b2e17c03"
down_revision: Union[str, None] = "c8d5fe5f2860"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    user_cols = {c["name"] for c in inspector.get_columns("users")}

    with op.batch_alter_table("users", schema=None) as batch_op:
        if "age_group" not in user_cols:
            batch_op.add_column(sa.Column("age_group", sa.String(length=16), nullable=False, server_default="26_59"))
        if "user_segment" not in user_cols:
            batch_op.add_column(sa.Column("user_segment", sa.String(length=32), nullable=False, server_default="adult"))
        if "accessibility_mode" not in user_cols:
            batch_op.add_column(sa.Column("accessibility_mode", sa.Boolean(), nullable=False, server_default=sa.false()))
        batch_op.drop_constraint("ck_users_role", type_="check")
        batch_op.create_check_constraint(
            "ck_users_role",
            "role IN ('child', 'teen', 'young_adult', 'adult', 'senior', 'parent', 'teacher', 'professional', 'admin')",
        )

    with op.batch_alter_table("child_profiles", schema=None) as batch_op:
        batch_op.drop_constraint("ck_child_age_group", type_="check")
        batch_op.create_check_constraint(
            "ck_child_age_group",
            "age_group IN ('7_10', '7_12', '11_13', '13_17', '14_17')",
        )

    if "safety_assistant_logs" not in inspector.get_table_names():
        op.create_table(
            "safety_assistant_logs",
            sa.Column("id", sa.String(length=36), nullable=False),
            sa.Column("user_id", sa.String(length=36), nullable=False),
            sa.Column("input_hash", sa.String(length=64), nullable=False),
            sa.Column("topic_category", sa.String(length=64), nullable=False),
            sa.Column("risk_level", sa.String(length=32), nullable=False),
            sa.Column("age_group", sa.String(length=16), nullable=False),
            sa.Column("has_embedded_url", sa.Boolean(), nullable=False),
            sa.Column("sensitive_redacted", sa.Boolean(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_safety_assistant_logs_input_hash"), "safety_assistant_logs", ["input_hash"], unique=False)
        op.create_index(op.f("ix_safety_assistant_logs_topic_category"), "safety_assistant_logs", ["topic_category"], unique=False)
        op.create_index(op.f("ix_safety_assistant_logs_user_id"), "safety_assistant_logs", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_safety_assistant_logs_user_id"), table_name="safety_assistant_logs")
    op.drop_index(op.f("ix_safety_assistant_logs_topic_category"), table_name="safety_assistant_logs")
    op.drop_index(op.f("ix_safety_assistant_logs_input_hash"), table_name="safety_assistant_logs")
    op.drop_table("safety_assistant_logs")

    with op.batch_alter_table("child_profiles", schema=None) as batch_op:
        batch_op.drop_constraint("ck_child_age_group", type_="check")
        batch_op.create_check_constraint(
            "ck_child_age_group",
            "age_group IN ('7_10', '11_13', '14_17')",
        )

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_constraint("ck_users_role", type_="check")
        batch_op.create_check_constraint(
            "ck_users_role",
            "role IN ('child', 'parent', 'teacher', 'admin')",
        )
        batch_op.drop_column("accessibility_mode")
        batch_op.drop_column("user_segment")
        batch_op.drop_column("age_group")
