// Inferred TypeScript contracts derived from rayyan-python-sdk (`[doc SRC-005]`)
export type DecisionValue = 1 | 0 | -1; // Include | Maybe | Exclude

export interface Review {
  id: number;
  title: string;
  description?: string | null;
  is_blind: boolean;
  archived: boolean;
}

export interface ExportFilters {
  author_format?: "lf" | "fl";
  include_abstracts?: number;
  include_decisions?: number;
  include_labels?: number;
  include_exclusion_reasons?: number;
  include_exclusion_reasons_col?: number; // requires all_decisions=1
  include_user_notes?: number;
  include_fulltexts?: number;
  include_questions?: number;
  all_decisions?: number;
  all_labels?: number;
  all_notes?: number;
  include_fields?: string[];
}

export interface ExtractionAnswerItem {
  text: string;
  source_excerpt?: string;
  pages?: number[];
}
