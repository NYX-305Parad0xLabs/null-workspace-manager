import sqlite3
import pytest
from uuid import uuid4

from workspace_manager.domain.models import (
    Environment,
    EnvironmentPolicyRef,
    MembershipRef,
    Project,
    ScopeBinding,
    Workspace,
    WorkspaceHistoryEntry,
    ScopeResolutionResult,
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


def _make_workspace() -> Workspace:
    return Workspace(id=str(uuid4()), name="W", description="" )


def test_workspace_and_project(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / "test.db")
    ws_service = WorkspaceService(repo)
    proj_service = ProjectService(repo)

    ws = ws_service.create(_make_workspace())
    proj = proj_service.create(Project(id=str(uuid4()), workspace_id=ws.id, name="P", description=""))

    assert ws_service.get(ws.id) is not None
    assert any(p.workspace_id == ws.id for p in proj_service.list(ws.id))


def test_environment_and_resolution(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / "test.db")
    env_service = EnvironmentService(repo)
    res_service = ScopeResolutionService(repo)
    ws_service = WorkspaceService(repo)
    proj_service = ProjectService(repo)

    ws = ws_service.create(_make_workspace())
    proj = proj_service.create(Project(id=str(uuid4()), workspace_id=ws.id, name="P2", description=""))
    env = env_service.create(Environment(id=str(uuid4()), name="env", project_id=proj.id, workspace_id=ws.id, type="production"))

    result = res_service.resolve("environment", env.id)
    assert result.workspace_id == ws.id
    assert result.environment_id == env.id


def test_membership_policy(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / "test.db")
    mem_service = MembershipService(repo)
    policy_service = PolicyService(repo)
    membership = mem_service.create(MembershipRef(id=str(uuid4()), identity_id="op", role="owner", scope_type="workspace", scope_id="ws"))
    policy = policy_service.create(EnvironmentPolicyRef(id=str(uuid4()), policy_id="policy", scope_type="workspace", scope_id="ws"))

    assert membership in mem_service.list("workspace", "ws")
    assert policy in policy_service.list("workspace", "ws")


def test_history(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / "test.db")
    hist_service = HistoryService(repo)
    entry = hist_service.append(WorkspaceHistoryEntry(id=str(uuid4()), workspace_id="ws", event="created"))
    assert hist_service.list("ws")[0].event == entry.event


def test_history_append_is_append_only(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / 'test.db')
    hist_service = HistoryService(repo)
    entry = WorkspaceHistoryEntry(id=str(uuid4()), workspace_id='ws', event='created')
    hist_service.append(entry)
    with pytest.raises(sqlite3.IntegrityError):
        hist_service.append(entry)


def test_resolution_includes_binding_refs(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / 'test.db')
    ws_service = WorkspaceService(repo)
    proj_service = ProjectService(repo)
    env_service = EnvironmentService(repo)
    binding_service = ScopeBindingService(repo)
    res_service = ScopeResolutionService(repo)
    workspace = ws_service.create(_make_workspace())
    project = proj_service.create(Project(id=str(uuid4()), workspace_id=workspace.id, name='P2', description=''))
    environment = env_service.create(Environment(id=str(uuid4()), name='env', project_id=project.id, workspace_id=workspace.id, type='production'))
    membership = MembershipRef(id=str(uuid4()), identity_id='ops', role='viewer', scope_type='environment', scope_id=environment.id)
    policy = EnvironmentPolicyRef(id=str(uuid4()), policy_id='policy-binding', scope_type='environment', scope_id=environment.id)
    binding = ScopeBinding(
        id=str(uuid4()),
        scope_type='environment',
        scope_id=environment.id,
        project_id=project.id,
        environment_id=environment.id,
        membership_refs=[membership],
        policy_refs=[policy],
    )
    binding_service.create(binding)
    result = res_service.resolve('environment', environment.id)
    assert membership in result.memberships
    assert policy in result.policies


def test_resolution_deduplicates_binding_refs(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / 'test.db')
    ws_service = WorkspaceService(repo)
    proj_service = ProjectService(repo)
    env_service = EnvironmentService(repo)
    mem_service = MembershipService(repo)
    policy_service = PolicyService(repo)
    binding_service = ScopeBindingService(repo)
    res_service = ScopeResolutionService(repo)

    workspace = ws_service.create(_make_workspace())
    project = proj_service.create(Project(id=str(uuid4()), workspace_id=workspace.id, name='P', description=''))
    environment = env_service.create(Environment(id=str(uuid4()), name='env', project_id=project.id, workspace_id=workspace.id, type='production'))

    direct_member = MembershipRef(
        id=str(uuid4()), identity_id='identity-dup', role='viewer',
        scope_type='environment', scope_id=environment.id
    )
    direct_policy = EnvironmentPolicyRef(
        id=str(uuid4()), policy_id='policy-dup', scope_type='environment', scope_id=environment.id
    )
    mem_service.create(direct_member)
    policy_service.create(direct_policy)

    binding_member_dup = MembershipRef(
        id=direct_member.id, identity_id=direct_member.identity_id, role=direct_member.role,
        scope_type=direct_member.scope_type, scope_id=direct_member.scope_id
    )
    binding_member_extra = MembershipRef(
        id=str(uuid4()), identity_id='identity-new', role='editor', scope_type='environment', scope_id=environment.id
    )
    binding_policy_dup = EnvironmentPolicyRef(
        id=direct_policy.id, policy_id=direct_policy.policy_id, scope_type=direct_policy.scope_type, scope_id=direct_policy.scope_id
    )
    binding_policy_extra = EnvironmentPolicyRef(
        id=str(uuid4()), policy_id='policy-new', scope_type='environment', scope_id=environment.id
    )
    binding = ScopeBinding(
        id=str(uuid4()), scope_type='environment', scope_id=environment.id,
        project_id=project.id, environment_id=environment.id,
        membership_refs=[binding_member_dup, binding_member_extra],
        policy_refs=[binding_policy_dup, binding_policy_extra],
    )
    binding_service.create(binding)

    result = res_service.resolve('environment', environment.id)

    assert any('direct scope provided' in entry for entry in result.trace)
    assert any(binding.id in entry for entry in result.trace)
    assert result.trace[-1] == f"final scope has {len(result.memberships)} membership refs and {len(result.policies)} policy refs"
    assert len(result.memberships) == 2
    assert len(result.policies) == 2
    assert binding_member_extra in result.memberships
    assert binding_policy_extra in result.policies



def test_binding_lifecycle_round_trip(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / 'test.db')
    binding_service = ScopeBindingService(repo)
    binding = ScopeBinding(
        id=str(uuid4()),
        scope_type='workspace',
        scope_id='ws-trace',
        project_id=None,
        environment_id=None,
        membership_refs=[],
        policy_refs=[],
    )
    binding_service.create(binding)
    listed = binding_service.list(scope_type='workspace', scope_id='ws-trace')
    assert binding in listed


def test_resolution_trace_order(tmp_path):
    repo = SQLiteWorkspaceRepository(tmp_path / 'test.db')
    ws_service = WorkspaceService(repo)
    proj_service = ProjectService(repo)
    env_service = EnvironmentService(repo)
    binding_service = ScopeBindingService(repo)
    res_service = ScopeResolutionService(repo)

    ws = ws_service.create(_make_workspace())
    proj = proj_service.create(Project(id=str(uuid4()), workspace_id=ws.id, name='P-trace', description=''))
    env = env_service.create(Environment(id=str(uuid4()), name='env', project_id=proj.id, workspace_id=ws.id, type='sandbox'))
    binding = ScopeBinding(
        id=str(uuid4()),
        scope_type='environment',
        scope_id=env.id,
        project_id=proj.id,
        environment_id=env.id,
        membership_refs=[],
        policy_refs=[],
    )
    binding_service.create(binding)

    trace = res_service.resolve('environment', env.id).trace
    assert trace[0].startswith('environment')
    assert any('binding' in entry for entry in trace[1:-1])
    assert trace[-1].startswith('final scope has')


def test_history_append_duplicate_persists_across_restarts(tmp_path):
    path = tmp_path / 'history.db'
    repo = SQLiteWorkspaceRepository(path)
    hist_service = HistoryService(repo)
    entry = WorkspaceHistoryEntry(id=str(uuid4()), workspace_id='ws', event='created')
    hist_service.append(entry)
    repo.conn.close()

    reopened = SQLiteWorkspaceRepository(path)
    reopened_history = HistoryService(reopened)
    with pytest.raises(sqlite3.IntegrityError):
        reopened_history.append(entry)
