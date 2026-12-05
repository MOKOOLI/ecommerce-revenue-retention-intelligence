"""Tenant-scoped workspace repository.

Every operation runs inside workspace_transaction, which applies PostgreSQL
RLS scope before issuing queries. Explicit workspace predicates are retained as
defence in depth. This repository is not exposed by an unauthenticated route.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, sessionmaker

from api.database import workspace_transaction
from api.models import AuditEvent, DataSource, ImportJob, Workspace
from api.security.workspace import WorkspaceContext


def workspace_select(model: type, context: WorkspaceContext) -> Select:
    """Build a select statement constrained to the verified workspace."""
    if model is Workspace:
        return select(model).where(Workspace.id == context.workspace_id)
    if not hasattr(model, "__table__") or "workspace_id" not in model.__table__.columns:
        raise TypeError("Model is not workspace-scoped")
    return select(model).where(model.workspace_id == context.workspace_id)


class WorkspaceRepository:
    """Persistence operations that cannot omit the workspace transaction scope."""

    def __init__(
        self,
        session_factory: sessionmaker[Session],
        context: WorkspaceContext,
    ) -> None:
        if not isinstance(context, WorkspaceContext):
            raise TypeError("A verified WorkspaceContext is required")
        self._session_factory = session_factory
        self._context = context

    def get_workspace(self) -> Workspace | None:
        with workspace_transaction(self._session_factory, self._context) as session:
            return session.scalar(workspace_select(Workspace, self._context))

    def list_data_sources(self) -> list[DataSource]:
        statement = workspace_select(DataSource, self._context).order_by(
            DataSource.created_at.desc()
        )
        with workspace_transaction(self._session_factory, self._context) as session:
            return list(session.scalars(statement).all())

    def get_data_source(self, data_source_id: UUID) -> DataSource | None:
        statement = workspace_select(DataSource, self._context).where(
            DataSource.id == data_source_id
        )
        with workspace_transaction(self._session_factory, self._context) as session:
            return session.scalar(statement)

    def create_data_source(
        self,
        *,
        name: str,
        source_type: str,
        configuration: dict | None = None,
    ) -> DataSource:
        if configuration is not None and not isinstance(configuration, dict):
            raise TypeError("configuration must be a dictionary")
        with workspace_transaction(self._session_factory, self._context) as session:
            record = DataSource(
                workspace_id=self._context.workspace_id,
                name=name.strip(),
                source_type=source_type,
                configuration=configuration or {},
                created_by_subject=self._context.subject,
            )
            session.add(record)
            session.flush()
            session.add(
                AuditEvent(
                    workspace_id=self._context.workspace_id,
                    actor_subject=self._context.subject,
                    action="data_source.created",
                    resource_type="data_source",
                    resource_id=str(record.id),
                    outcome="success",
                    event_metadata={"source_type": source_type},
                )
            )
            return record

    def list_import_jobs(self, *, limit: int = 50) -> list[ImportJob]:
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        statement = workspace_select(ImportJob, self._context).order_by(
            ImportJob.created_at.desc()
        ).limit(limit)
        with workspace_transaction(self._session_factory, self._context) as session:
            return list(session.scalars(statement).all())
