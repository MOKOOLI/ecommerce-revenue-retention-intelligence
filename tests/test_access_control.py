import pytest

from src.access_control import (
    Membership,
    Permission,
    Role,
    WorkspaceAccessError,
    has_permission,
    require_permission,
)


@pytest.mark.parametrize(
    ("role", "permission", "expected"),
    [
        (Role.OWNER, Permission.MANAGE_WORKSPACE, True),
        (Role.ADMIN, Permission.MANAGE_MEMBERS, True),
        (Role.ANALYST, Permission.IMPORT_DATA, True),
        (Role.ANALYST, Permission.MANAGE_MEMBERS, False),
        (Role.VIEWER, Permission.VIEW_DASHBOARD, True),
        (Role.VIEWER, Permission.EXPORT_DATA, False),
    ],
)
def test_role_permission_matrix(role, permission, expected):
    membership = Membership("workspace-a", "user-1", role)
    assert has_permission(
        membership, workspace_id="workspace-a", permission=permission
    ) is expected


def test_cross_workspace_access_is_denied():
    membership = Membership("workspace-a", "user-1", Role.OWNER)
    assert not has_permission(
        membership,
        workspace_id="workspace-b",
        permission=Permission.VIEW_DASHBOARD,
    )


def test_inactive_and_missing_memberships_fail_closed():
    inactive = Membership("workspace-a", "user-1", Role.OWNER, is_active=False)
    assert not has_permission(
        inactive,
        workspace_id="workspace-a",
        permission=Permission.MANAGE_WORKSPACE,
    )
    assert not has_permission(
        None,
        workspace_id="workspace-a",
        permission=Permission.VIEW_DASHBOARD,
    )


def test_require_permission_raises_for_scope_or_role_violation():
    viewer = Membership("workspace-a", "user-1", Role.VIEWER)
    with pytest.raises(WorkspaceAccessError):
        require_permission(
            viewer,
            workspace_id="workspace-a",
            permission=Permission.MANAGE_MEMBERS,
        )
    with pytest.raises(WorkspaceAccessError):
        require_permission(
            viewer,
            workspace_id="workspace-b",
            permission=Permission.VIEW_DASHBOARD,
        )
