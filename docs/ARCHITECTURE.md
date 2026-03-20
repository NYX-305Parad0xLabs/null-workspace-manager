# Architecture

`null-workspace-manager` keeps workspace/project/environment data durable inside a SQLite store so every scope object is inspectable while keeping identity/auth external.

- `workspace_manager/domain`: Pydantic models for workspaces, projects, environments, memberships, policies, bindings, resolution results, and history entries; all timestamps are recorded as timezone-aware UTC snapshots.
- `workspace_manager/repositories/sqlite_store.py`: single `SQLiteWorkspaceRepository` persisting workspaces/projects/environments/memberships/policies/bindings/history as deterministic JSON.
- `workspace_manager/services`: management services for each artifact plus a scope-resolution service and a demo seeder. `HistoryService` enforces append-only writes for workspace history.
- `workspace_manager/resolution`: resolution logic that walks workspace/project/environment scopes, merges direct references with those embedded inside `ScopeBinding` entries, and returns memberships/policies attached to the scope plus trace entries that highlight direct counts, binding contributions, deduped references, and the final totals you can audit.
- `workspace_manager/api`: FastAPI surface exposing create/list endpoints and scope resolution/history operations.
