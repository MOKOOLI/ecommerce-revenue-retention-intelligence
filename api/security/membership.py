"""Resolve a workspace only after an identity provider has verified the subject.

This module does not validate JWTs. Its caller must pass the stable subject
claim from a cryptographically validated identity token, never a request field.
The requested workspace UUID is used only as a transaction-local RLS filter;
an active membership and active workspace are still required.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from api.database import apply_workspace_id_scope
from api.models import Workspace, WorkspaceMembership
from api.security.workspace import WorkspaceContext


class WorkspaceMembershipNotFound(PermissionError):
    """Raised when the verified identity has no active membership in the workspace."""


def resolve_workspace_context(
    session_factory: sessionmaker[Session],
    *,
    requested_workspace_id: UUID,
    verified_subject: str,
) -> WorkspaceContext:
    """Resolve a trusted context using a verified identity and persisted membership."""
    if not isinstance(requested_workspace_id, UUID):
        raise TypeError("requested_workspace_id must be a UUID")
    if not isinstance(verified_subject, str) or not verified_subject.strip():
        raise ValueError("verified_subject must be a non-empty verified identity")

    statement = (
        select(WorkspaceMembership.id)
        .join(Workspace, Workspace.id == WorkspaceMembership.workspace_id)
        .where(
            WorkspaceMembership.workspace_id == requested_workspace_id,
            WorkspaceMembership.identity_subject == verified_subject,
            WorkspaceMembership.is_active.is_(True),
            Workspace.status == "active",
        )
    )
    with session_factory() as session:
        with session.begin():
            # This candidate scope does not grant access: RLS plus the subject
            # and active-membership predicates determine whether a row exists.
            apply_workspace_id_scope(session, requested_workspace_id)
            membership_id = session.scalar(statement)
            if membership_id is None:
                raise WorkspaceMembershipNotFound(
                    "No active membership exists for this identity and workspace"
                )

    return WorkspaceContext(
        workspace_id=requested_workspace_id,
        subject=verified_subject,
    )
