// Clean-room TypeScript model definitions inferred for Nested Knowledge (L4 doc-reconstructed)
export type ScreeningMode = 'standard' | 'dual' | 'two_pass' | 'dual_two_pass' | 'criteria_based';
export type ReviewerType = 'human' | 'robot_screener' | 'smart_screener' | 'adjudicator';
export type AppraisalSystem = 'sign_2011' | 'sign_2019' | 'rob1' | 'rob2' | 'jbi_2020' | 'nos' | 'robins_i' | 'quadas_2' | 'robis' | 'robias' | 'roboas';
export type UsageRightValue = 'unrestricted' | 'grant' | 'deny' | 'unknown';

export interface NestVersion {
  id: string;
  nestId: string;
  name: string;
  capturedAt: string;
  totalRecords: number;
  includedRecords: number;
  isSynthesisPinned: boolean;
}

export interface UsageRightRule {
  id: string;
  organizationId: string;
  tier: 'abstract_engine' | 'full_text_issn';
  targetKey: string;
  origin: 'manual' | 'rightfind';
  aiMlUse: UsageRightValue;
}
