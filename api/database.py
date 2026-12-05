"""Database primitives; no connection is opened at import time."""
from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from api.security.workspace import WorkspaceContext


def database_url() -> str:
    """Return the configured database URL or fail explicitly."""
    value = os.getenv("DATABASE_URL", "").strip()
    if not value:
        raise RuntimeError("DATABASE_URL is not configured")
    return value


def normalize_database_url(value: str) -> str:
    """Prefer the installed psycopg 3 driver for standard PostgreSQL URLs."""
    parsed = make_url(value)
    if parsed.drivername in {"postgres", "postgresql"}:
        parsed = parsed.set(drivername="postgresql+psycopg")
    return parsed.render_as_string(hide_password=False)


def create_database_engine(url: str | None = None) -> Engine:
    """Create an engine on demand; callers own its lifecycle."""
    resolved = normalize_database_url(url or database_url())
    return create_engine(resolved, pool_pre_ping=True)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def apply_workspace_id_scope(session: Session, workspace_id: object) -> None:
    """Set a candidate workspace scope inside a trusted membership-resolution transaction.

    The candidate ID is only a query boundary, not proof of authorization. The
    caller must still verify an active membership for the cryptographically
    verified identity before constructing WorkspaceContext.
    """
    from uuid import UUID

    if not isinstance(workspace_id, UUID):
        raise TypeError("workspace_id must be a UUID")
    if session.get_bind().dialect.name != "postgresql":
        raise RuntimeError("Workspace RLS scope is supported only on PostgreSQL")
    if not session.in_transaction():
        raise RuntimeError("Workspace RLS scope must be set inside an active transaction")
    session.execute(
        text("SELECT set_config('app.current_workspace_id', :workspace_id, true)"),
        {"workspace_id": str(workspace_id)},
    )


def apply_workspace_scope(session: Session, context: WorkspaceContext) -> None:
    """Set transaction-local PostgreSQL RLS scope from an authorized context."""
    apply_workspace_id_scope(session, context.workspace_id)


@contextmanager
def workspace_transaction(
    session_factory: sessionmaker[Session],
    context: WorkspaceContext,
) -> Iterator[Session]:
    """Yield a transaction with RLS scope set before application queries.

    The caller must supply a WorkspaceContext created by trusted server-side
    authentication and membership validation. PostgreSQL's SET LOCAL setting
    is automatically cleared when the transaction ends.
    """
    with session_factory() as session:
        with session.begin():
            apply_workspace_scope(session, context)
            yield session
