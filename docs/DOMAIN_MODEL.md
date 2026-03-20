# Domain Model

- `Workspace`, `Project`, `Environment`: core tenants with metadata/timestamps (all stored as UTC-aware instants via `_utcnow`).
- `MembershipRef`, `EnvironmentPolicyRef`: external identity/policy references scoped to workspaces/projects/environments.
- `ScopeBinding`: explicitly links scope identifiers with memberships/policies.
- `ScopeResolutionResult`: deterministic answer surfaces showing workspace/project/environment memberships and policies plus a trace that logs direct scope counts, binding contributions, duplicate suppression, and final totals.
- `WorkspaceHistoryEntry`: immutable history entries capturing updates to workspace state.
