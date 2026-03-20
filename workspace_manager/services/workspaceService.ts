import { Workspace, Project, Environment, MembershipRef, ScopeBinding, ScopeResolutionResult, WorkspaceHistoryEntry } from '../domain/models';
import { WorkspaceRepository } from '../repositories/workspaceRepository';

export class WorkspaceService {
  constructor(private repo = new WorkspaceRepository()) {}

  registerWorkspace(workspace: Workspace): void {
    this.repo.saveWorkspace(workspace);
  }

  addProject(project: Project): void {
    this.repo.saveProject(project);
  }

  addEnvironment(environment: Environment): void {
    this.repo.saveEnvironment(environment);
  }

  addMembership(member: MembershipRef): void {
    this.repo.addMembership(member);
  }

  bindScope(binding: ScopeBinding): void {
    this.repo.addBinding(binding);
  }

  resolveScope(scopeId: string, scopeType: ScopeBinding['scopeType']): ScopeResolutionResult {
    const binding = this.repo.resolveScope(scopeId, scopeType);
    const result: ScopeResolutionResult = {
      scopeId,
      scopeType,
    };
    if (binding && scopeType === 'environment') {
      result.environment = this.repo.getEnvironment(scopeId);
    }
    if (binding) {
      result.metadata = { resolved: true, bindingId: binding.bindingId };
    }
    return result;
  }

  recordHistory(entry: WorkspaceHistoryEntry): void {
    this.repo.logHistory(entry);
  }

  history(): WorkspaceHistoryEntry[] {
    return this.repo.history();
  }
}
