from typing import Dict, List, Optional

from pydantic import BaseModel
from workspace_manager.domain.models import (
    EnvironmentType,
    WorkspaceStatus,
    ScopeBinding,
    MembershipRef,
    EnvironmentPolicyRef,
)


class WorkspaceCreate(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    metadata: Dict[str, str] = {}
    status: WorkspaceStatus = WorkspaceStatus.active


class ProjectCreate(BaseModel):
    id: str
    workspace_id: str
    name: str
    description: Optional[str] = None
    metadata: Dict[str, str] = {}


class EnvironmentCreate(BaseModel):
    id: str
    name: str
    workspace_id: str
    project_id: str
    type: EnvironmentType
    metadata: Dict[str, str] = {}


class MembershipCreate(BaseModel):
    id: str
    identity_id: str
    role: str
    scope_type: str
    scope_id: str
    metadata: Dict[str, str] = {}


class PolicyCreate(BaseModel):
    id: str
    policy_id: str
    scope_type: str
    scope_id: str
    metadata: Dict[str, str] = {}


class BindingCreate(BaseModel):
    id: str
    scope_type: str
    scope_id: str
    project_id: Optional[str] = None
    environment_id: Optional[str] = None
    metadata: Dict[str, str] = {}


class ResolveRequest(BaseModel):
    scope_type: str
    scope_id: str


class HistoryEventCreate(BaseModel):
    id: str
    workspace_id: str
    event: str
    details: Dict[str, str] = {}
