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
from workspace_manager.services.management import (
    EnvironmentService,
    HistoryService,
    MembershipService,
    PolicyService,
    ProjectService,
    ScopeBindingService,
    WorkspaceService,
)


def seed_demo(
    workspace_service: WorkspaceService,
    project_service: ProjectService,
    environment_service: EnvironmentService,
    membership_service: MembershipService,
    policy_service: PolicyService,
    binding_service: ScopeBindingService,
    history_service: HistoryService,
) -> None:
    workspace = Workspace(id="ws-100", name="Parad0x Workspace", description="Seed workspace")
    workspace_service.create(workspace)

    project = Project(
        id="proj-100",
        workspace_id=workspace.id,
        name="Core Project",
        description="Seed project",
    )
    project_service.create(project)

    env1 = Environment(
        id="env-prod",
        name="production",
        project_id=project.id,
        workspace_id=workspace.id,
        type="production",
    )
    env2 = Environment(
        id="env-staging",
        name="staging",
        project_id=project.id,
        workspace_id=workspace.id,
        type="staging",
    )
    environment_service.create(env1)
    environment_service.create(env2)

    membership_service.create(
        MembershipRef(
            id=str(uuid4()),
            identity_id="operator-1",
            role="owner",
            scope_type="workspace",
            scope_id=workspace.id,
        )
    )
    membership_service.create(
        MembershipRef(
            id=str(uuid4()),
            identity_id="operator-2",
            role="op",
            scope_type="environment",
            scope_id=env1.id,
        )
    )

    policy_service.create(
        EnvironmentPolicyRef(
            id=str(uuid4()),
            policy_id="policy-1",
            scope_type="project",
            scope_id=project.id,
        )
    )

    binding_service.create(
        ScopeBinding(
            id=str(uuid4()),
            scope_type="workspace",
            scope_id=workspace.id,
            project_id=project.id,
            environment_id=env1.id,
            membership_refs=membership_service.list("environment", env1.id),
            policy_refs=policy_service.list("project", project.id),
        )
    )

    history_service.append(
        WorkspaceHistoryEntry(
            id=str(uuid4()),
            workspace_id=workspace.id,
            event="workspace.created",
            details={"created_by": "seed"},
        )
    )
