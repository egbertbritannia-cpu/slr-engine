export type SynthesisType = 'systematic_review' | 'systematic_map';
export type QuestionType = 'PICO' | 'PIT' | 'PO';
export type ScreeningStage = 'kappa_pilot' | 'title' | 'abstract' | 'full_text';
export type Decision = 'include' | 'exclude';

export interface EvidenceSynthesis {
  id: number;
  title: string;
  synthesisType: SynthesisType;
  questionType: QuestionType;
  coordinatorId: number;
  isPublic: boolean;
  updatedAt: string;
}
