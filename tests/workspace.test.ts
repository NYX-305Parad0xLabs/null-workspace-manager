import { describe, it, expect } from 'vitest';
import { WorkspaceService } from '../workspace_manager/services/workspaceService';

describe('workspace manager', () => {
  it('registers workspaces and records history', () => {
    const service = new WorkspaceService();
    service.registerWorkspace({ workspaceId: 'ws-1', name: 'Alpha' });
    const history = service.history();
    expect(history).toHaveLength(1);
    expect(history[0].action).toBe('workspace saved');
  });

  it('resolves environment scope when binding present', () => {
    const service = new WorkspaceService();
    service.addEnvironment({ environmentId: 'env-1', projectId: 'proj-1', name: 'Dev', lifecycle: 'dev' });
    service.bindScope({ bindingId: 'bind-1', scopeId: 'env-1', scopeType: 'environment', subjectId: 'user:1' });
    const resolved = service.resolveScope('env-1', 'environment');
    expect(resolved.environment?.environmentId).toBe('env-1');
    expect(resolved.metadata?.resolved).toBe(true);
  });
});
