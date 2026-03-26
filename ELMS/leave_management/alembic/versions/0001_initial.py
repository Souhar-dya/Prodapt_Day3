"""initial schema

Revision ID: 0001_initial
Revises: 
Create Date: 2026-03-25
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    user_role = sa.Enum("ADMIN", "MANAGER", "EMPLOYEE", name="user_role")
    leave_status = sa.Enum("PENDING", "APPROVED", "REJECTED", name="leave_status")
    user_role.create(op.get_bind(), checkfirst=True)
    leave_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password", sa.String(length=255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("department_id", sa.Integer(), nullable=True),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "departments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("manager_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["manager_id"], ["users.id"]),
    )
    op.create_index("ix_departments_id", "departments", ["id"])
    op.create_unique_constraint("uq_departments_name", "departments", ["name"])
    op.create_unique_constraint("uq_departments_manager_id", "departments", ["manager_id"])

    op.create_foreign_key("fk_users_department_id", "users", "departments", ["department_id"], ["id"])

    op.create_table(
        "leave_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("employee_id", sa.Integer(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("reason", sa.String(length=500), nullable=False),
        sa.Column("status", leave_status, nullable=False),
        sa.Column("approved_by", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["employee_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["approved_by"], ["users.id"]),
    )
    op.create_index("ix_leave_requests_id", "leave_requests", ["id"])
    op.create_index("ix_leave_requests_employee_id", "leave_requests", ["employee_id"])


def downgrade() -> None:
    op.drop_index("ix_leave_requests_employee_id", table_name="leave_requests")
    op.drop_index("ix_leave_requests_id", table_name="leave_requests")
    op.drop_table("leave_requests")

    op.drop_constraint("fk_users_department_id", "users", type_="foreignkey")
    op.drop_constraint("uq_departments_manager_id", "departments", type_="unique")
    op.drop_constraint("uq_departments_name", "departments", type_="unique")
    op.drop_index("ix_departments_id", table_name="departments")
    op.drop_table("departments")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")

    sa.Enum(name="leave_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="user_role").drop(op.get_bind(), checkfirst=True)
