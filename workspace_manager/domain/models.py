from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class WorkspaceStatus(str, Enum):
    active = "active"
    suspended = "suspended"
    archived = "archived"


class EnvironmentType(str, Enum):
    production = "production"
    staging = "staging"
    sandbox = "sandbox"


class Workspace(BaseModel):
    id: str
    name: str
    description: Optional[str]
    status: WorkspaceStatus = WorkspaceStatus.active
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utcnow)


class Project(BaseModel):
    id: str
    workspace_id: str
    name: str
    description: Optional[str]
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utcnow)


class Environment(BaseModel):
    id: str
    name: str
    project_id: str
    workspace_id: str
    type: EnvironmentType
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utcnow)


class MembershipRef(BaseModel):
    id: str
    identity_id: str
    role: str
    scope_type: str
    scope_id: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utcnow)


class EnvironmentPolicyRef(BaseModel):
    id: str
    policy_id: str
    scope_type: str
    scope_id: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utcnow)


class ScopeBinding(BaseModel):
    id: str
    scope_type: str
    scope_id: str
    project_id: Optional[str]
    environment_id: Optional[str]
    membership_refs: List[MembershipRef] = Field(default_factory=list)
    policy_refs: List[EnvironmentPolicyRef] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utcnow)


class ScopeResolutionResult(BaseModel):
    workspace_id: str
    project_id: Optional[str]
    environment_id: Optional[str]
    memberships: List[MembershipRef]
    policies: List[EnvironmentPolicyRef]
    trace: List[str] = Field(default_factory=list)


class WorkspaceHistoryEntry(BaseModel):
    id: str
    workspace_id: str
    event: str
    details: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utcnow)
