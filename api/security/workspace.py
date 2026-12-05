"""Trusted workspace context passed from server-side authentication.

Only construct this object after validating an identity token and confirming an
active workspace membership. Never build it from request-body or query values.
"""
from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class WorkspaceContext:
    workspace_id: UUID
    subject: str

    def __post_init__(self) -> None:
        if not isinstance(self.workspace_id, UUID):
            raise TypeError("workspace_id must be a UUID")
        if not isinstance(self.subject, str) or not self.subject.strip():
            raise ValueError("subject must be a non-empty verified identity")

