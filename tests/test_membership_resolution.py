from contextlib import contextmanager
from uuid import uuid4

import pytest
from sqlalchemy.dialects import postgresql

from api.models import Workspace, WorkspaceMembership
from api.security.membership import (
    WorkspaceMembershipNotFound,
    resolve_workspace_context,
)


class FakeSession:
    def __init__(self, result):
        self.result = result
        self.statement = None

    def begin(self):
        return _NullContext()

    def scalar(self, statement):
        self.statement = statement
        return self.result


class _NullContext:
    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


def fake_factory(session):
    @contextmanager
    def factory():
        yield session
    return factory


def test_resolver_returns_context_only_after_active_membership_match(monkeypatch):
    workspace_id = uuid4()
    subject = "oidc|verified-user-123"
    session = FakeSession(result=uuid4())
    monkeypatch.setattr(
        "api.security.membership.apply_workspace_id_scope",
        lambda current_session, candidate: (
            candidate == workspace_id and current_session is session
        ),
    )

    context = resolve_workspace_context(
        fake_factory(session),
        requested_workspace_id=workspace_id,
        verified_subject=subject,
    )

    assert context.workspace_id == workspace_id
    assert context.subject == subject
    compiled = session.statement.compile(dialect=postgresql.dialect())
    sql = str(compiled)
    assert "workspace_memberships.workspace_id" in sql
    assert "workspace_memberships.identity_subject" in sql
    assert "workspace_memberships.is_active IS true" in sql
    assert "workspaces.status" in sql


def test_resolver_denies_missing_membership(monkeypatch):
    session = FakeSession(result=None)
    monkeypatch.setattr(
        "api.security.membership.apply_workspace_id_scope",
        lambda *_args: None,
    )
    with pytest.raises(WorkspaceMembershipNotFound):
        resolve_workspace_context(
            fake_factory(session),
            requested_workspace_id=uuid4(),
            verified_subject="verified-subject",
        )


@pytest.mark.parametrize(
    ("workspace_id", "subject", "error"),
    [
        ("not-a-uuid", "verified-subject", TypeError),
        (uuid4(), "  ", ValueError),
    ],
)
def test_resolver_validates_untrusted_inputs(workspace_id, subject, error):
    with pytest.raises(error):
        resolve_workspace_context(
            fake_factory(FakeSession(None)),
            requested_workspace_id=workspace_id,
            verified_subject=subject,
        )
