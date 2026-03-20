from typing import List
from uuid import uuid4

from workspace_manager.domain.models import (
    Environment,
    EnvironmentPolicyRef,
    MembershipRef,
    Project,
    ScopeBinding,
    Workspace,
    WorkspaceHistoryEntry,
)
from workspace_manager.repositories.sqlite_store import SQLiteWorkspaceRepository


class WorkspaceService:
    def __init__(self, repository: SQLiteWorkspaceRepository):
        self._repo = repository

    def create(self, workspace: Workspace) -> Workspace:
        self._repo.save_workspace(workspace)
        return workspace

    def list(self) -> List[Workspace]:
        return self._repo.list_workspaces()

    def get(self, workspace_id: str) -> Workspace | None:
        return self._repo.get_workspace(workspace_id)


class ProjectService:
    def __init__(self, repository: SQLiteWorkspaceRepository):
        self._repo = repository

    def create(self, project: Project) -> Project:
        self._repo.save_project(project)
        return project

    def list(self, workspace_id: str | None = None) -> List[Project]:
        return self._repo.list_projects(workspace_id)


class EnvironmentService:
    def __init__(self, repository: SQLiteWorkspaceRepository):
        self._repo = repository

    def create(self, environment: Environment) -> Environment:
        self._repo.save_environment(environment)
        return environment

    def list(self, workspace_id: str | None = None, project_id: str | None = None) -> List[Environment]:
        return self._repo.list_environments(workspace_id, project_id)


class MembershipService:
    def __init__(self, repository: SQLiteWorkspaceRepository):
        self._repo = repository

    def create(self, membership: MembershipRef) -> MembershipRef:
        self._repo.save_membership(membership)
        return membership

    def list(self, scope_type: str, scope_id: str) -> List[MembershipRef]:
        return self._repo.list_memberships(scope_type, scope_id)


class PolicyService:
    def __init__(self, repository: SQLiteWorkspaceRepository):
        self._repo = repository

    def create(self, policy: EnvironmentPolicyRef) -> EnvironmentPolicyRef:
        self._repo.save_policy(policy)
        return policy

    def list(self, scope_type: str, scope_id: str) -> List[EnvironmentPolicyRef]:
        return self._repo.list_policies(scope_type, scope_id)


class ScopeBindingService:
    def __init__(self, repository: SQLiteWorkspaceRepository):
        self._repo = repository

    def create(self, binding: ScopeBinding) -> ScopeBinding:
        self._repo.save_scope_binding(binding)
        return binding

    def list(self, scope_type: str | None = None, scope_id: str | None = None) -> List[ScopeBinding]:
        return self._repo.list_bindings(scope_type, scope_id)


class HistoryService:
    def __init__(self, repository: SQLiteWorkspaceRepository):
        self._repo = repository

    def append(self, entry: WorkspaceHistoryEntry) -> WorkspaceHistoryEntry:
        self._repo.append_history(entry)
        return entry

    def list(self, workspace_id: str) -> List[WorkspaceHistoryEntry]:
        return self._repo.list_history(workspace_id)
