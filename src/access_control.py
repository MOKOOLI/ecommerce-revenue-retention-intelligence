"""Framework-independent workspace authorization policy.

This module defines the authorization contract for a future multi-tenant app.
It is deliberately not wired to Streamlit session state: identity must come
from a trusted authentication provider before these checks can be relied on.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Role(str, Enum):
    OWNER = "owner"
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class Permission(str, Enum):
    VIEW_DASHBOARD = "view_dashboard"
    IMPORT_DATA = "import_data"
    EXPORT_DATA = "export_data"
    MANAGE_MEMBERS = "manage_members"
    MANAGE_WORKSPACE = "manage_workspace"


@dataclass(frozen=True, slots=True)
class Workspace:
    id: str
    name: str


@dataclass(frozen=True, slots=True)
class Membership:
    workspace_id: str
    user_id: str
    role: Role
    is_active: bool = True


_ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.OWNER: frozenset(Permission),
    Role.ADMIN: frozenset(
        {
            Permission.VIEW_DASHBOARD,
            Permission.IMPORT_DATA,
            Permission.EXPORT_DATA,
            Permission.MANAGE_MEMBERS,
            Permission.MANAGE_WORKSPACE,
        }
    ),
    Role.ANALYST: frozenset(
        {
            Permission.VIEW_DASHBOARD,
            Permission.IMPORT_DATA,
            Permission.EXPORT_DATA,
        }
    ),
    Role.VIEWER: frozenset({Permission.VIEW_DASHBOARD}),
}


class WorkspaceAccessError(PermissionError):
    """Raised when a user is not authorized for a workspace operation."""


def has_permission(
    membership: Membership | None,
    *,
    workspace_id: str,
    permission: Permission,
) -> bool:
    """Return whether an active membership grants a permission in this workspace."""
    if membership is None or not membership.is_active:
        return False
    if not workspace_id or membership.workspace_id != workspace_id:
        return False
    return permission in _ROLE_PERMISSIONS.get(membership.role, frozenset())


def require_permission(
    membership: Membership | None,
    *,
    workspace_id: str,
    permission: Permission,
) -> None:
    """Enforce workspace scope and role permission; fail closed by default."""
    if not has_permission(
        membership, workspace_id=workspace_id, permission=permission
    ):
        raise WorkspaceAccessError(
            f"Access denied for workspace operation: {permission.value}"
        )
