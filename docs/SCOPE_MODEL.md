# Scope Model

Scope resolution is always explicit:
- `workspace` scope returns memberships/policies tied to the workspace id.
- `project` scope resolves to its parent workspace while returning project-level references.
- `environment` scope resolves both project and workspace along with its environment-specific references.
- Each binding keeps a mirror of memberships/policies for quick lookup and auditability; the resolver merges those embedded references with direct scope data, recording direct scope counts, binding contributions, duplicate suppression, and final totals in the trace.

## Example trace

Resolving `environment env-1` might produce this trace (trace strings are produced in order):

```
environment env-1 resolved to project proj-9 and workspace ws-3
environment env-1 direct scope provided 0 membership refs and 0 policy refs
binding binding-abc (environment:env-1) added 1 memberships and 1 policies (skipped 0 duplicate members, 0 duplicate policies)
final scope has 1 membership refs and 1 policy refs
```

This output shows the ordered contributions: the direct scope metadata, the binding that injected extra refs, and the final totals you can verify against the resolved lists.
