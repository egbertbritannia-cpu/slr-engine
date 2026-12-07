export type WorkflowMode = 'single' | 'single_qc' | 'dual' | 'dual_principal' | 'calibration';
export type UserRole = 'owner' | 'co_owner' | 'judicator' | 'principal_reviewer' | 'reviewer' | 'librarian' | 'assistant' | 'viewer';
export type ScreeningVote = 'yes' | 'maybe' | 'exclude';

export interface ScreeningDecision {
  citeId: number;
  userId: string;
  stage: 'abstract' | 'full_text';
  vote: ScreeningVote;
  excludeReason?: string;
  isFinalConsensus: boolean;
}
