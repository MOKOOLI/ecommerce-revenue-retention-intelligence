from sqlalchemy import ForeignKeyConstraint, UniqueConstraint

from api.models import AuditEvent, Base, DataSource, ImportJob, Workspace, WorkspaceMembership


def test_workspace_model_registry_contains_all_tenant_tables():
    assert set(Base.metadata.tables) == {
        "workspaces",
        "workspace_memberships",
        "data_sources",
        "import_jobs",
        "audit_events",
    }


def test_workspace_membership_has_workspace_scoped_identity_uniqueness():
    constraints = WorkspaceMembership.__table__.constraints
    assert any(
        isinstance(item, UniqueConstraint)
        and set(item.columns.keys()) == {"workspace_id", "identity_subject"}
        for item in constraints
    )


def test_import_job_enforces_composite_workspace_data_source_reference():
    constraints = ImportJob.__table__.constraints
    composite = [
        item for item in constraints
        if isinstance(item, ForeignKeyConstraint)
        and len(item.elements) == 2
    ]
    assert len(composite) == 1
    assert {element.target_fullname for element in composite[0].elements} == {
        "data_sources.workspace_id",
        "data_sources.id",
    }


def test_tenant_owned_models_all_include_workspace_id():
    for model in (WorkspaceMembership, DataSource, ImportJob, AuditEvent):
        assert "workspace_id" in model.__table__.columns


def test_audit_metadata_maps_to_database_metadata_column():
    assert "metadata" in AuditEvent.__table__.columns
    assert AuditEvent.__table__.columns["metadata"].nullable is False


def test_workspace_primary_key_is_uuid_and_server_generated():
    assert str(Workspace.__table__.columns["id"].type) == "CHAR(32)" or         Workspace.__table__.columns["id"].type.__class__.__name__ == "Uuid"
    assert Workspace.__table__.columns["id"].server_default is not None
