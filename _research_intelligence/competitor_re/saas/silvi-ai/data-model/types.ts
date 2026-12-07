export type TagType = 'text' | 'numeric' | 'category';
export type RobFramework = 'RoB2' | 'AMSTAR2' | 'NOS';
export type ProvenanceStatus = 'ai_pending' | 'approved';

export interface ExtractedValue {
  id: string;
  studyId: string;
  tagId: string;
  value: string;
  pdfAnchorJson?: Record<string, unknown>;
  provenanceStatus: ProvenanceStatus;
}
