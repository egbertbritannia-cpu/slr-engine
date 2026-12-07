// TypeScript projection of SciSpace L4 product & billing entities [doc SRC-002] [doc SRC-008]

export type PlanTier = 'free' | 'premium' | 'advanced' | 'max' | 'enterprise';
export type ModelTier = 'Lite' | 'Pro' | 'Expert' | 'Max Thinking';

export interface SubscriptionCreditLedger {
  accountId: string;
  planTier: PlanTier;
  billingCycle: 'monthly' | 'annual';
  autoRenew: boolean;
  monthlyCreditLimit: number;
  creditsRemaining: number;
  purchasedAt: string;
  canceledAt: string | null;
}

export interface IndexedPaper {
  paperId: string;
  title: string;
  abstract: string | null;
  doi: string | null;
  fullTextPdfUrl: string | null;
  openAccess: boolean;
}

export interface AgentTaskRun {
  taskId: string;
  agentType: 'deep_research' | 'slr' | 'biomedical' | 'peer_review' | 'visual';
  modelTier: ModelTier;
  status: 'running' | 'completed' | 'stalled' | 'failed';
  creditsConsumed: number;
  apiCostUsd: number | null;
  parallelSlotIndex: number;
}
