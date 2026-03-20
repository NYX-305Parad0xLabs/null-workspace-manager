from pathlib import Path

from fastapi import FastAPI, HTTPException

from workspace_manager.api.schemas import (
    BindingCreate,
    EnvironmentCreate,
    HistoryEventCreate,
    MembershipCreate,
    PolicyCreate,
    ProjectCreate,
    ResolveRequest,
    WorkspaceCreate,
)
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
from workspace_manager.resolution.service import ScopeResolutionService
from workspace_manager.services.management import (
    EnvironmentService,
    HistoryService,
    MembershipService,
    PolicyService,
    ProjectService,
    ScopeBindingService,
    WorkspaceService,
)
from workspace_manager.services.seed import seed_demo

app = FastAPI(title="null-workspace-manager")

data_dir = Path("data")
repo = SQLiteWorkspaceRepository(data_dir / "workspace_manager.db")
workspace_service = WorkspaceService(repo)
project_service = ProjectService(repo)
environment_service = EnvironmentService(repo)
membership_service = MembershipService(repo)
policy_service = PolicyService(repo)
binding_service = ScopeBindingService(repo)
history_service = HistoryService(repo)
resolution_service = ScopeResolutionService(repo)
seeded = False


@app.on_event("startup")
def startup() -> None:
    global seeded
    if not seeded:
        seed_demo(
            workspace_service,
            project_service,
            environment_service,
            membership_service,
            policy_service,
            binding_service,
            history_service,
        )
        seeded = True


@app.post("/api/workspaces")
def create_workspace(payload: WorkspaceCreate) -> Workspace:
    workspace = Workspace(**payload.model_dump())
    return workspace_service.create(workspace)


@app.get("/api/workspaces")
def list_workspaces() -> list[Workspace]:
    return workspace_service.list()


@app.get("/api/workspaces/{workspace_id}")
def get_workspace(workspace_id: str) -> Workspace:
    workspace = workspace_service.get(workspace_id)
    if not workspace:
        raise HTTPException(status_code=404, detail="workspace not found")
    return workspace


@app.post("/api/projects")
def create_project(payload: ProjectCreate) -> Project:
    project = Project(**payload.model_dump())
    return project_service.create(project)


@app.get("/api/projects")
def list_projects() -> list[Project]:
    return project_service.list()


@app.post("/api/environments")
def create_environment(payload: EnvironmentCreate) -> Environment:
    env = Environment(**payload.model_dump())
    return environment_service.create(env)


@app.get("/api/environments")
def list_environments() -> list[Environment]:
    return environment_service.list()


@app.post("/api/scope-bindings")
def create_binding(payload: BindingCreate) -> ScopeBinding:
    binding = ScopeBinding(**payload.model_dump())
    return binding_service.create(binding)


@app.get("/api/scope-bindings")
def list_bindings() -> list[ScopeBinding]:
    return binding_service.list()


@app.post("/api/resolve")
def resolve_scope(payload: ResolveRequest):
    return resolution_service.resolve(payload.scope_type, payload.scope_id)


@app.post("/api/memberships")
def append_membership(payload: MembershipCreate) -> MembershipRef:
    return membership_service.create(MembershipRef(**payload.model_dump()))


@app.post("/api/policies")
def append_policy(payload: PolicyCreate) -> EnvironmentPolicyRef:
    return policy_service.create(EnvironmentPolicyRef(**payload.model_dump()))


@app.post("/api/history")
def append_history(payload: HistoryEventCreate) -> WorkspaceHistoryEntry:
    entry = WorkspaceHistoryEntry(**payload.model_dump())
    return history_service.append(entry)


@app.get("/api/history/{workspace_id}")
def get_history(workspace_id: str) -> list[WorkspaceHistoryEntry]:
    return history_service.list(workspace_id)
