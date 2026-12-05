"""Tenant-scoped persistence repositories."""
from api.repositories.workspace import WorkspaceRepository, workspace_select

__all__ = ["WorkspaceRepository", "workspace_select"]
