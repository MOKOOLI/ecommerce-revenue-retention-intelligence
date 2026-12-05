"""Workspace and tenant-owned persistence models.

These mappings describe the reviewed PostgreSQL migration. They do not run
migrations or establish identity trust; callers must use a verified
WorkspaceContext and a transaction-scoped RLS session.
"""
from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    JSON,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from api.models.base import Base

_JSON_DOCUMENT = JSON().with_variant(JSONB, "postgresql")
_UUID_DEFAULT = text("gen_random_uuid()")
_JSON_DEFAULT = text("'{}'::jsonb")


class Workspace(Base):
    __tablename__ = "workspaces"
    __table_args__ = (
        CheckConstraint("length(trim(name)) BETWEEN 2 AND 120", name="ck_workspaces_name_length"),
        CheckConstraint("status IN ('active', 'suspended', 'archived')", name="ck_workspaces_status"),
    )

    id: Mapped[object] = mapped_column(Uuid(as_uuid=True), primary_key=True, server_default=_UUID_DEFAULT)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, server_default=text("'active'"))
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


class WorkspaceMembership(Base):
    __tablename__ = "workspace_memberships"
    __table_args__ = (
        CheckConstraint("length(trim(identity_subject)) > 0", name="ck_memberships_subject_nonempty"),
        CheckConstraint("role IN ('owner', 'admin', 'analyst', 'viewer')", name="ck_memberships_role"),
        UniqueConstraint("workspace_id", "identity_subject", name="uq_memberships_workspace_subject"),
        UniqueConstraint("workspace_id", "id", name="uq_memberships_workspace_id_id"),
        Index("idx_memberships_subject", "identity_subject", "is_active"),
    )

    id: Mapped[object] = mapped_column(Uuid(as_uuid=True), primary_key=True, server_default=_UUID_DEFAULT)
    workspace_id: Mapped[object] = mapped_column(Uuid(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    identity_subject: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


class DataSource(Base):
    __tablename__ = "data_sources"
    __table_args__ = (
        CheckConstraint("length(trim(name)) BETWEEN 1 AND 160", name="ck_data_sources_name_length"),
        CheckConstraint("source_type IN ('csv_upload', 'xlsx_upload', 'shopify', 'woocommerce', 'api')", name="ck_data_sources_type"),
        CheckConstraint("status IN ('active', 'paused', 'error', 'deleted')", name="ck_data_sources_status"),
        UniqueConstraint("workspace_id", "id", name="uq_data_sources_workspace_id_id"),
        Index("idx_data_sources_workspace_created", "workspace_id", "created_at"),
    )

    id: Mapped[object] = mapped_column(Uuid(as_uuid=True), primary_key=True, server_default=_UUID_DEFAULT)
    workspace_id: Mapped[object] = mapped_column(Uuid(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[str] = mapped_column(String(24), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'active'"))
    secret_reference: Mapped[str | None] = mapped_column(Text)
    configuration: Mapped[dict] = mapped_column(_JSON_DOCUMENT, nullable=False, server_default=_JSON_DEFAULT)
    created_by_subject: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


class ImportJob(Base):
    __tablename__ = "import_jobs"
    __table_args__ = (
        CheckConstraint("status IN ('queued', 'processing', 'succeeded', 'failed', 'cancelled')", name="ck_import_jobs_status"),
        CheckConstraint("source_rows >= 0", name="ck_import_jobs_source_rows_nonnegative"),
        CheckConstraint("accepted_rows >= 0", name="ck_import_jobs_accepted_rows_nonnegative"),
        CheckConstraint("rejected_rows >= 0", name="ck_import_jobs_rejected_rows_nonnegative"),
        UniqueConstraint("workspace_id", "idempotency_key", name="uq_import_jobs_workspace_idempotency"),
        UniqueConstraint("workspace_id", "id", name="uq_import_jobs_workspace_id_id"),
        ForeignKeyConstraint(
            ["workspace_id", "data_source_id"],
            ["data_sources.workspace_id", "data_sources.id"],
            name="fk_import_jobs_workspace_data_source",
        ),
        Index("idx_import_jobs_workspace_created", "workspace_id", "created_at"),
        Index("idx_import_jobs_workspace_status", "workspace_id", "status"),
    )

    id: Mapped[object] = mapped_column(Uuid(as_uuid=True), primary_key=True, server_default=_UUID_DEFAULT)
    workspace_id: Mapped[object] = mapped_column(Uuid(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    data_source_id: Mapped[object | None] = mapped_column(Uuid(as_uuid=True))
    requested_by_subject: Mapped[str] = mapped_column(Text, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'queued'"))
    source_rows: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default=text("0"))
    accepted_rows: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default=text("0"))
    rejected_rows: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default=text("0"))
    safe_error_code: Mapped[str | None] = mapped_column(String(80))
    started_at: Mapped[object | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[object | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (
        CheckConstraint("length(trim(action)) BETWEEN 1 AND 120", name="ck_audit_events_action_length"),
        CheckConstraint("length(trim(resource_type)) BETWEEN 1 AND 80", name="ck_audit_events_resource_type_length"),
        CheckConstraint("outcome IN ('allowed', 'denied', 'success', 'failure')", name="ck_audit_events_outcome"),
        Index("idx_audit_events_workspace_created", "workspace_id", "created_at"),
    )

    id: Mapped[object] = mapped_column(Uuid(as_uuid=True), primary_key=True, server_default=_UUID_DEFAULT)
    workspace_id: Mapped[object] = mapped_column(Uuid(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    actor_subject: Mapped[str] = mapped_column(Text, nullable=False)
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(Text)
    outcome: Mapped[str] = mapped_column(String(16), nullable=False)
    event_metadata: Mapped[dict] = mapped_column("metadata", _JSON_DOCUMENT, nullable=False, server_default=_JSON_DEFAULT)
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
