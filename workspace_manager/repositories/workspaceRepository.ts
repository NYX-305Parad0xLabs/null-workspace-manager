import { Workspace, Project, Environment, ScopeBinding, MembershipRef, WorkspaceHistoryEntry } from '../domain/models';
import { Persistence } from '../store/persistence';

export class WorkspaceRepository {
  constructor(private persistence = new Persistence()) {}

  saveWorkspace(workspace: Workspace): void {
    this.persistence.workspaces.set(workspace.workspaceId, workspace);
    this.persistence.history.push({
      entryId: `history-${Date.now()}`,
      workspaceId: workspace.workspaceId,
      actorId: '-',
      action: 'workspace saved',
      timestamp: new Date().toISOString(),
    });
  }

  listWorkspaces(): Workspace[] {
    return Array.from(this.persistence.workspaces.values());
  }

  saveProject(project: Project): void {
    this.persistence.projects.set(project.projectId, project);
  }

  listProjects(workspaceId: string): Project[] {
    return Array.from(this.persistence.projects.values()).filter(p => p.workspaceId === workspaceId);
  }

  saveEnvironment(environment: Environment): void {
    this.persistence.environments.set(environment.environmentId, environment);
  }

  listEnvironments(projectId: string): Environment[] {
    return Array.from(this.persistence.environments.values()).filter(e => e.projectId === projectId);
  }

  getEnvironment(environmentId: string): Environment | undefined {
    return this.persistence.environments.get(environmentId);
  }

  addMembership(membership: MembershipRef): void {
    this.persistence.memberships.set(membership.memberId, membership);
  }

  addBinding(binding: ScopeBinding): void {
    this.persistence.bindings.set(binding.bindingId, binding);
  }

  resolveScope(scopeId: string, type: ScopeBinding['scopeType']): ScopeBinding | undefined {
    return Array.from(this.persistence.bindings.values()).find(b => b.scopeId === scopeId && b.scopeType === type);
  }

  logHistory(entry: WorkspaceHistoryEntry): void {
    this.persistence.history.push(entry);
  }

  history(): WorkspaceHistoryEntry[] {
    return [...this.persistence.history];
  }
}
