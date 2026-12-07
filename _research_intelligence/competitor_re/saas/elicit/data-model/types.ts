// TypeScript projection of Elicit API v2.0.0 OpenAPI 3.1.0 schemas [doc SRC-003]

export type SessionStatus =
  | 'processing'
  | 'pausedForInsufficientQuota'
  | 'completed'
  | 'failed'
  | 'unknown';

export type SystematicReviewStage =
  | 'gathering_sources'
  | 'screening_abstract'
  | 'screening_fulltext'
  | 'extracting_data'
  | 'generating_report'
  | 'done';

export interface Paper {
  elicitId: string | null;
  title: string;
  authors: string[];
  year: number | null;
  abstract: string | null;
  doi: string | null;
  pmid: string | null;
  venue: string | null;
  citedByCount: number | null;
  urls: string[];
  studyTypeTags: string[];
  journalQuartile: number | null;
  fullTextUrl: string | null;
}

export interface SystematicReviewSessionDetail {
  type: string;
  sessionId: string;
  status: SessionStatus;
  executionStage: SystematicReviewStage | null;
  url: string;
  isPublic: boolean;
  dataFreshness: string | null;
  exportsStatus: 'ready' | 'generating' | 'unavailable';
  links: { self: string; resume?: string | null };
}

export interface AgentSessionDetail {
  type: string;
  sessionId: string;
  status: SessionStatus;
  title: string;
  url: string;
  source: 'user' | 'api' | 'mcp' | 'agent_session';
  createdAt: string;
  isPublic: boolean;
  links: { self: string; resume?: string | null };
}

export interface Routine {
  id: string;
  createdAt: string;
  updatedAt: string;
  name: string;
  status: 'active' | 'paused';
  pauseReason: string | null;
  removedAt: string | null;
  removedReason: 'user' | 'session_removed' | 'session_deleted' | null;
  sessionId: string;
  instruction: string;
  schedule: Record<string, unknown>;
  ownerNotificationLevel: 'all_runs' | 'output_or_attention' | 'attention_only' | 'none';
  connectorAccess: boolean;
}

export interface LibrarySource {
  id: string;
  title: string | null;
  authors: string[];
  year: number | null;
  venue: string | null;
  abstract: string | null;
  doi: string | null;
  url: string | null;
  elicitId: string | null;
  pdfUrls: string[];
  collectionIds: string[];
  role: 'writer' | 'reader';
  fullTextStatus: 'pending' | 'available' | 'unavailable';
  createdAt: string;
  updatedAt: string;
}

export interface GetUsageResponse {
  hasUsageRemaining: boolean;
  percentUsed: number;
  periodStart: string;
  periodEnd: string;
  extraUsage: Record<string, unknown>;
}
