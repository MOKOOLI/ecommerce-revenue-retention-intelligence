from uuid import uuid4

import pytest
from sqlalchemy import text

from api.database import (
    create_database_engine,
    create_session_factory,
    database_url,
    workspace_transaction,
)
from api.security.workspace import WorkspaceContext


def test_database_url_requires_explicit_configuration(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL is not configured"):
        database_url()


def test_database_engine_can_be_created_without_connecting():
    engine = create_database_engine("sqlite+pysqlite:///:memory:")
    try:
        assert engine.dialect.name == "sqlite"
    finally:
        engine.dispose()


def test_workspace_context_requires_uuid_and_verified_subject():
    with pytest.raises(TypeError, match="workspace_id must be a UUID"):
        WorkspaceContext(workspace_id="not-a-uuid", subject="subject-123")
    with pytest.raises(ValueError, match="non-empty verified identity"):
        WorkspaceContext(workspace_id=uuid4(), subject="  ")


def test_workspace_rls_scope_refuses_non_postgres_sessions():
    engine = create_database_engine("sqlite+pysqlite:///:memory:")
    try:
        factory = create_session_factory(engine)
        context = WorkspaceContext(workspace_id=uuid4(), subject="verified-subject")
        with pytest.raises(RuntimeError, match="only on PostgreSQL"):
            with workspace_transaction(factory, context):
                pass
    finally:
        engine.dispose()


def test_database_session_factory_supports_transactional_queries():
    engine = create_database_engine("sqlite+pysqlite:///:memory:")
    try:
        factory = create_session_factory(engine)
        with factory.begin() as session:
            value = session.execute(text("SELECT 7")).scalar_one()
        assert value == 7
    finally:
        engine.dispose()
