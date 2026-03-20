# Lifecycle

1. Create a `Workspace` via POST `/api/workspaces`.
2. Attach a `Project` using POST `/api/projects` (ties to workspace).
3. Attach `Environment` objects to a project and workspace (POST `/api/environments`).
4. Append `MembershipRef` and `EnvironmentPolicyRef` entries for each scope horizon.
5. Create `ScopeBinding` artifacts when complex lookups (memberships + policies) must stay synchronized. Resolution draws both the direct scope references and the binding-held membership/policy lists, logging each binding path in the trace along with how many refs were deduplicated.
6. Run `/api/resolve` to get a `ScopeResolutionResult` for any workspace/project/environment; the trace now reports direct scope counts and a final summary of resolved refs so maintainers understand why a ref is included.
7. Append `WorkspaceHistoryEntry` records whenever workspace state changes; history writes are append-only and timestamped in UTC.
