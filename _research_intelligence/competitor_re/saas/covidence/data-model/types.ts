// Inferred domain types for Covidence (L4 public documentation)
export type ScreeningVoteValue = 'yes' | 'no' | 'maybe';
export type ReferenceStage = 'import' | 'ineligible_non_rct' | 'dup' | 'title_abstract' | 'irrelevant' | 'full_text' | 'excluded' | 'included';
export type ExtractionTool = 'extraction_1' | 'extraction_2';

export interface CovidenceReview {
  id: string;
  title: string;
  screenersRequired: 1 | 2;
  extractionTool: ExtractionTool;
  rctAutoExclude: boolean;
}
