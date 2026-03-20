from typing import List, Tuple

from workspace_manager.domain.models import (
    EnvironmentPolicyRef,
    MembershipRef,
    ScopeBinding,
    ScopeResolutionResult,
)
from workspace_manager.repositories.sqlite_store import SQLiteWorkspaceRepository


class ScopeResolutionService:
    def __init__(self, repository: SQLiteWorkspaceRepository):
        self._repo = repository

    def resolve(self, scope_type: str, scope_id: str) -> ScopeResolutionResult:
        memberships: List[MembershipRef] = []
        policies: List[EnvironmentPolicyRef] = []
        workspace_id: str | None = None
        project_id: str | None = None
        environment_id: str | None = None
        trace: List[str] = []
        binding_scopes: List[Tuple[str, str]] = []
        direct_members_count = 0
        direct_policies_count = 0

        if scope_type == "workspace":
            workspace_id = scope_id
            memberships = self._repo.list_memberships(scope_type, scope_id)
            policies = self._repo.list_policies(scope_type, scope_id)
            trace.append("computed workspace scope")
            binding_scopes = [("workspace", scope_id)]
            direct_members_count = len(memberships)
            direct_policies_count = len(policies)
        elif scope_type == "project":
            project = self._repo.get_project(scope_id)
            if not project:
                raise ValueError(f"project {scope_id} not found")
            workspace_id = project.workspace_id
            project_id = project.id
            memberships = self._repo.list_memberships(scope_type, scope_id)
            policies = self._repo.list_policies(scope_type, scope_id)
            trace.append(f"project {scope_id} resolved to workspace {workspace_id}")
            binding_scopes = [("workspace", workspace_id), ("project", project_id)]
            direct_members_count = len(memberships)
            direct_policies_count = len(policies)
        elif scope_type == "environment":
            env = self._repo.get_environment(scope_id)
            if not env:
                raise ValueError(f"environment {scope_id} not found")
            workspace_id = env.workspace_id
            project_id = env.project_id
            environment_id = env.id
            memberships = self._repo.list_memberships(scope_type, scope_id)
            policies = self._repo.list_policies(scope_type, scope_id)
            trace.append(
                f"environment {scope_id} resolved to project {project_id} and workspace {workspace_id}"
            )
            binding_scopes = [
                ("workspace", workspace_id),
                ("project", project_id),
                ("environment", environment_id),
            ]
            direct_members_count = len(memberships)
            direct_policies_count = len(policies)
        else:
            raise ValueError(f"unsupported scope type {scope_type}")

        self._record_direct_scope(scope_type, scope_id, direct_members_count, direct_policies_count, trace)
        self._apply_bindings(memberships, policies, binding_scopes, trace)
        trace.append(
            f"final scope has {len(memberships)} membership refs and {len(policies)} policy refs"
        )

        return ScopeResolutionResult(
            workspace_id=workspace_id,
            project_id=project_id,
            environment_id=environment_id,
            memberships=memberships,
            policies=policies,
            trace=trace,
        )

    def _apply_bindings(
        self,
        memberships: List[MembershipRef],
        policies: List[EnvironmentPolicyRef],
        binding_scopes: List[Tuple[str, str]],
        trace: List[str],
    ) -> None:
        seen_members = {m.id for m in memberships}
        seen_policies = {p.id for p in policies}
        seen_bindings: set[str] = set()
        for scope_type, scope_id in binding_scopes:
            if not scope_id:
                continue
            bindings = self._repo.list_bindings(scope_type, scope_id)
            for binding in bindings:
                if binding.id in seen_bindings:
                    continue
                seen_bindings.add(binding.id)
                added_members = 0
                added_policies = 0
                for member in binding.membership_refs:
                    if member.id in seen_members:
                        continue
                    memberships.append(member)
                    seen_members.add(member.id)
                    added_members += 1
                for policy in binding.policy_refs:
                    if policy.id in seen_policies:
                        continue
                    policies.append(policy)
                    seen_policies.add(policy.id)
                    added_policies += 1
                duplicates_members = len(binding.membership_refs) - added_members
                duplicates_policies = len(binding.policy_refs) - added_policies
                trace.append(
                    f"binding {binding.id} ({scope_type}:{scope_id}) added {added_members} memberships and {added_policies} policies"
                    f" (skipped {duplicates_members} duplicate members, {duplicates_policies} duplicate policies)"
                )

    def _record_direct_scope(
        self,
        scope_type: str,
        scope_id: str,
        membership_count: int,
        policy_count: int,
        trace: List[str],
    ) -> None:
        trace.append(
            f"{scope_type} {scope_id} direct scope provided {membership_count} membership refs and {policy_count} policy refs"
        )
