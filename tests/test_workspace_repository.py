from uuid import uuid4

import pytest
from sqlalchemy.dialects import postgresql

from api.models import DataSource, ImportJob, Workspace
from api.repositories.workspace import workspace_select
from api.security.workspace import WorkspaceContext


def test_workspace_select_uses_workspace_primary_key_scope():
    context = WorkspaceContext(uuid4(), "verified-subject")
    statement = workspace_select(Workspace, context)
    compiled = statement.compile(dialect=postgresql.dialect())
    assert "workspaces.id =" in str(compiled)
    assert context.workspace_id in compiled.params.values()


@pytest.mark.parametrize("model", [DataSource, ImportJob])
def test_tenant_owned_select_always_contains_workspace_predicate(model):
    context = WorkspaceContext(uuid4(), "verified-subject")
    statement = workspace_select(model, context)
    compiled = statement.compile(dialect=postgresql.dialect())
    assert f"{model.__tablename__}.workspace_id =" in str(compiled)
    assert context.workspace_id in compiled.params.values()


def test_repository_select_rejects_non_tenant_model():
    context = WorkspaceContext(uuid4(), "verified-subject")
    with pytest.raises(TypeError, match="not workspace-scoped"):
        workspace_select(WorkspaceContext, context)


def test_repository_rejects_unverified_context_shape():
    from api.repositories.workspace import WorkspaceRepository

    with pytest.raises(TypeError, match="WorkspaceContext"):
        WorkspaceRepository(object(), object())


def test_import_job_limit_is_bounded_by_repository_contract():
    # Keep the public pagination boundary explicit and testable without a live DB.
    from api.repositories.workspace import WorkspaceRepository

    repository = WorkspaceRepository(object(), WorkspaceContext(uuid4(), "verified-subject"))
    with pytest.raises(ValueError, match="between 1 and 100"):
        repository.list_import_jobs(limit=101)
