export interface Workspace {
  workspaceId: string;
  name: string;
  owner?: string;
  description?: string;
}

export interface Project {
  projectId: string;
  workspaceId: string;
  name: string;
  tags?: string[];
}

export interface Environment {
  environmentId: string;
  projectId: string;
  name: string;
  lifecycle: 'dev' | 'staging' | 'prod';
  policies?: EnvironmentPolicyRef[];
}

export interface ScopeBinding {
  bindingId: string;
  scopeId: string;
  scopeType: 'workspace' | 'project' | 'environment';
  subjectId: string;
}

export interface MembershipRef {
  memberId: string;
  name: string;
  role: string;
  subjectType: 'user' | 'service';
  workspaceId: string;
}

export interface EnvironmentPolicyRef {
  policyId: string;
  description?: string;
  enforced: boolean;
}

export interface ScopeResolutionResult {
  scopeId: string;
  scopeType: 'workspace' | 'project' | 'environment';
  environment?: Environment;
  metadata?: Record<string, unknown>;
}

export interface WorkspaceHistoryEntry {
  entryId: string;
  workspaceId: string;
  actorId: string;
  action: string;
  timestamp: string;
  details?: Record<string, unknown>;
}
