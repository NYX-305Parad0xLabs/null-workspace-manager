# null-workspace-manager

Local-first workspace/project/environment scoping layer for Parad0x components.

## Get started

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
python -m uvicorn workspace_manager.api.app:app --reload
```



## Quick view
- FastAPI app keeps workspace/project/environment data in SQLite without auth; `workspace_manager/services` handle lifecycle while `resolution.service` merges direct scope references with bindings and records trace entries for auditability.
- Resolution traces now include direct scope counts, binding contributions, duplicate suppression, and final totals. See the Scope Model doc for a concrete trace example.
- History is append-only (HistoryService uses SQLite PKs), so replaying the ledger after restarts preserves the immutable record of workspace events.
- Demo data seeds workspaces, projects, environments, bindings, and history when `NULL_WORKSPACE_MANAGER_DEMO` is enabled, keeping the default run clean.

## Docs
- [Architecture](docs/ARCHITECTURE.md)
- [Domain model](docs/DOMAIN_MODEL.md)
- [Lifecycle](docs/LIFECYCLE.md)
- [Scope model](docs/SCOPE_MODEL.md)

