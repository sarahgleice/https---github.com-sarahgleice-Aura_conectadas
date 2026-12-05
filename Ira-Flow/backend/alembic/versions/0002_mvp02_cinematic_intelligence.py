"""MVP 0.2 schema expansion: Storyboard 23 fields, ProjectMemory v1, and AnalysisRun.

Revision ID: 0002_mvp02
Revises: 0001_initial
Create Date: 2026-12-02 11:30:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_mvp02"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("project_memories") as batch_op:
        batch_op.add_column(sa.Column("cinematic_tone", sa.Text(), nullable=True))
        batch_op.add_column(
            sa.Column(
                "visual_references_summary",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'"),
            )
        )
        batch_op.add_column(
            sa.Column(
                "recurring_objects",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'"),
            )
        )
        batch_op.add_column(
            sa.Column(
                "character_identities",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'"),
            )
        )
        batch_op.add_column(
            sa.Column(
                "environment_profiles",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'"),
            )
        )
        batch_op.add_column(
            sa.Column(
                "previous_decisions",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'"),
            )
        )
        batch_op.add_column(
            sa.Column(
                "aesthetic_approved",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            )
        )

    with op.batch_alter_table("scenes") as batch_op:
        batch_op.add_column(
            sa.Column("narrative_context", sa.Text(), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column("original_script_excerpt", sa.Text(), nullable=True)
        )
        batch_op.add_column(
            sa.Column("location", sa.String(length=200), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column("time_of_day", sa.String(length=80), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column("emotional_tone", sa.String(length=120), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column("framing", sa.String(length=160), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column("depth_of_field", sa.String(length=120), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column("composition", sa.Text(), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column(
                "color_temperature", sa.String(length=100), nullable=False, server_default=""
            )
        )
        batch_op.add_column(
            sa.Column("color_palette", sa.String(length=240), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column("visual_description", sa.Text(), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column(
                "confirmed_traits",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'"),
            )
        )
        batch_op.add_column(
            sa.Column(
                "undefined_traits",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'"),
            )
        )
        batch_op.add_column(sa.Column("structured_prompt", sa.JSON(), nullable=True))

    op.create_table(
        "analysis_runs",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("script_id", sa.String(length=36), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("current_stage", sa.String(length=80), nullable=False),
        sa.Column("current_agent", sa.String(length=120), nullable=False),
        sa.Column("progress_percent", sa.Integer(), nullable=False),
        sa.Column("stages", sa.JSON(), nullable=False),
        sa.Column("model_requested", sa.String(length=160), nullable=True),
        sa.Column("model_used", sa.String(length=160), nullable=True),
        sa.Column("total_tokens", sa.Integer(), nullable=False),
        sa.Column("error_code", sa.String(length=80), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["script_id"], ["scripts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_analysis_runs_project_id", "analysis_runs", ["project_id"])
    op.create_index("ix_analysis_runs_script_id", "analysis_runs", ["script_id"])


def downgrade() -> None:
    op.drop_index("ix_analysis_runs_script_id", table_name="analysis_runs")
    op.drop_index("ix_analysis_runs_project_id", table_name="analysis_runs")
    op.drop_table("analysis_runs")

    with op.batch_alter_table("scenes") as batch_op:
        batch_op.drop_column("structured_prompt")
        batch_op.drop_column("undefined_traits")
        batch_op.drop_column("confirmed_traits")
        batch_op.drop_column("visual_description")
        batch_op.drop_column("color_palette")
        batch_op.drop_column("color_temperature")
        batch_op.drop_column("composition")
        batch_op.drop_column("depth_of_field")
        batch_op.drop_column("framing")
        batch_op.drop_column("emotional_tone")
        batch_op.drop_column("time_of_day")
        batch_op.drop_column("location")
        batch_op.drop_column("original_script_excerpt")
        batch_op.drop_column("narrative_context")

    with op.batch_alter_table("project_memories") as batch_op:
        batch_op.drop_column("aesthetic_approved")
        batch_op.drop_column("previous_decisions")
        batch_op.drop_column("environment_profiles")
        batch_op.drop_column("character_identities")
        batch_op.drop_column("recurring_objects")
        batch_op.drop_column("visual_references_summary")
        batch_op.drop_column("cinematic_tone")
