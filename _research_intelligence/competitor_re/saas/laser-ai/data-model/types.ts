// Clean-room TypeScript model definitions inferred for Laser AI (L4 doc-reconstructed)
export type OrgRole = 'owner' | 'administrator' | 'library_manager' | 'data_manager' | 'member';
export type ProjectRole = 'manager' | 'senior_researcher' | 'researcher' | 'librarian' | 'visitor';
export type ConfidenceBucket = 'very_high' | 'high' | 'medium' | 'low_mixed';
export type ScreeningStage = 'tiab' | 'full_text';
export type ScreeningDecisionValue = 'include' | 'exclude' | 'postpone';
export type AiSuggestionStatus = 'manual' | 'ai_pending' | 'ai_accepted' | 'ai_modified' | 'ai_rejected';

export interface DuplicateCluster {
  id: string;
  projectId: string;
  primaryReferenceId: string;
  minPairScore: number;
  confidenceBucket: ConfidenceBucket;
  status: 'pending' | 'confirmed' | 'split';
  lockedByUserId: string | null;
}

export interface ExtractedEntry {
  id: string;
  referenceId: string;
  formVersionId: string;
  fieldId: string;
  subsectionInstanceId: string | null;
  valueText: string | null;
  vocabularyTermId: string | null;
  pdfSpanAnchor: { page: number; rects?: number[][]; quote?: string } | null;
  aiSuggestionStatus: AiSuggestionStatus;
  qaStatus: 'pending' | 'validated' | 'cleaned';
}
