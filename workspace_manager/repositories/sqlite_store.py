import json
import sqlite3
from pathlib import Path
from typing import List, Optional

from workspace_manager.domain.models import (
    Environment,
    EnvironmentPolicyRef,
    MembershipRef,
    Project,
    ScopeBinding,
    Workspace,
    WorkspaceHistoryEntry,
)


class SQLiteWorkspaceRepository:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._ensure_tables()

    def _ensure_tables(self) -> None:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS workspaces (
                id TEXT PRIMARY KEY,
                content TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                workspace_id TEXT,
                content TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS environments (
                id TEXT PRIMARY KEY,
                project_id TEXT,
                workspace_id TEXT,
                content TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS memberships (
                id TEXT PRIMARY KEY,
                content TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS policies (
                id TEXT PRIMARY KEY,
                content TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS scope_bindings (
                id TEXT PRIMARY KEY,
                content TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id TEXT PRIMARY KEY,
                workspace_id TEXT,
                content TEXT
            )
            """
        )
        self.conn.commit()

    def save_workspace(self, workspace: Workspace) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO workspaces VALUES (?, ?)",
            (workspace.id, workspace.model_dump_json()),
        )
        self.conn.commit()

    def list_workspaces(self) -> List[Workspace]:
        cursor = self.conn.execute("SELECT content FROM workspaces ORDER BY ROWID DESC")
        return [Workspace.model_validate_json(row["content"]) for row in cursor]

    def get_workspace(self, workspace_id: str) -> Optional[Workspace]:
        row = self.conn.execute("SELECT content FROM workspaces WHERE id = ?", (workspace_id,)).fetchone()
        if not row:
            return None
        return Workspace.model_validate_json(row["content"])

    def save_project(self, project: Project) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO projects VALUES (?, ?, ?)",
            (project.id, project.workspace_id, project.model_dump_json()),
        )
        self.conn.commit()

    def list_projects(self, workspace_id: Optional[str] = None) -> List[Project]:
        sql = "SELECT content FROM projects"
        params: List[str] = []
        if workspace_id:
            sql += " WHERE workspace_id = ?"
            params.append(workspace_id)
        sql += " ORDER BY ROWID DESC"
        cursor = self.conn.execute(sql, params)
        return [Project.model_validate_json(row["content"]) for row in cursor]

    def get_project(self, project_id: str) -> Optional[Project]:
        row = self.conn.execute("SELECT content FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not row:
            return None
        return Project.model_validate_json(row["content"])


    def save_environment(self, env: Environment) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO environments VALUES (?, ?, ?, ?)",
            (env.id, env.project_id, env.workspace_id, env.model_dump_json()),
        )
        self.conn.commit()

    def list_environments(self, workspace_id: Optional[str] = None, project_id: Optional[str] = None) -> List[Environment]:
        sql = "SELECT content FROM environments"
        clauses: List[str] = []
        params: List[str] = []
        if workspace_id:
            clauses.append("workspace_id = ?")
            params.append(workspace_id)
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY ROWID DESC"
        cursor = self.conn.execute(sql, params)
        return [Environment.model_validate_json(row["content"]) for row in cursor]

    def get_environment(self, environment_id: str) -> Optional[Environment]:
        row = self.conn.execute("SELECT content FROM environments WHERE id = ?", (environment_id,)).fetchone()
        if not row:
            return None
        return Environment.model_validate_json(row["content"])


    def save_membership(self, membership: MembershipRef) -> None:
        self.conn.execute("INSERT OR REPLACE INTO memberships VALUES (?, ?)", (membership.id, membership.model_dump_json()))
        self.conn.commit()

    def list_memberships(self, scope_type: Optional[str] = None, scope_id: Optional[str] = None) -> List[MembershipRef]:
        sql = "SELECT content FROM memberships"
        clauses: List[str] = []
        params: List[str] = []
        if scope_type:
            clauses.append("json_extract(content, '$.scope_type') = ?")
            params.append(scope_type)
        if scope_id:
            clauses.append("json_extract(content, '$.scope_id') = ?")
            params.append(scope_id)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        cursor = self.conn.execute(sql, params)
        return [MembershipRef.model_validate_json(row["content"]) for row in cursor]

    def save_policy(self, policy: EnvironmentPolicyRef) -> None:
        self.conn.execute("INSERT OR REPLACE INTO policies VALUES (?, ?)", (policy.id, policy.model_dump_json()))
        self.conn.commit()

    def list_policies(self, scope_type: Optional[str] = None, scope_id: Optional[str] = None) -> List[EnvironmentPolicyRef]:
        sql = "SELECT content FROM policies"
        clauses: List[str] = []
        params: List[str] = []
        if scope_type:
            clauses.append("json_extract(content, '$.scope_type') = ?")
            params.append(scope_type)
        if scope_id:
            clauses.append("json_extract(content, '$.scope_id') = ?")
            params.append(scope_id)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        cursor = self.conn.execute(sql, params)
        return [EnvironmentPolicyRef.model_validate_json(row["content"]) for row in cursor]

    def save_scope_binding(self, binding: ScopeBinding) -> None:
        self.conn.execute("INSERT OR REPLACE INTO scope_bindings VALUES (?, ?)", (binding.id, binding.model_dump_json()))
        self.conn.commit()

    def list_bindings(self, scope_type: Optional[str] = None, scope_id: Optional[str] = None) -> List[ScopeBinding]:
        sql = "SELECT content FROM scope_bindings"
        clauses: List[str] = []
        params: List[str] = []
        if scope_type:
            clauses.append("json_extract(content, '$.scope_type') = ?")
            params.append(scope_type)
        if scope_id:
            clauses.append("json_extract(content, '$.scope_id') = ?")
            params.append(scope_id)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        cursor = self.conn.execute(sql, params)
        return [ScopeBinding.model_validate_json(row["content"]) for row in cursor]

    def append_history(self, entry: WorkspaceHistoryEntry) -> None:
        self.conn.execute(
            "INSERT INTO history (id, workspace_id, content) VALUES (?, ?, ?)",
            (entry.id, entry.workspace_id, entry.model_dump_json()),
        )
        self.conn.commit()

    def list_history(self, workspace_id: str) -> List[WorkspaceHistoryEntry]:
        cursor = self.conn.execute("SELECT content FROM history WHERE workspace_id = ? ORDER BY ROWID DESC", (workspace_id,))
        return [WorkspaceHistoryEntry.model_validate_json(row["content"]) for row in cursor]
