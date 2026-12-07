// TypeScript interfaces directly reflecting DistillerSR OpenAPI v1.5.0 schemas (`[doc SRC-005]`)
export interface LevelSettings {
  id: number;
  name: string;
  type: string;
  save_draft: boolean;
  agreement_level: string;
  disagreement_result: string;
  users_to_process: number;
  users_to_exclude: number[];
  skippable: boolean;
  enable_qc: boolean;
  enable_continuous_qc: boolean;
  bypass_final_reviewer: boolean;
  enable_rerank: boolean;
  smart_pico_highlighting: boolean;
  smart_ae_highlighting: boolean;
  ai_evidence: boolean;
  ai_suggestions: boolean;
}

export interface LevelFormSettings {
  parent_form_id: number | null;
  is_repeatable: boolean;
  hide_abstract: boolean;
  display_order: number;
  allow_title_screening: boolean;
  is_optional: boolean;
  randomize_title: boolean;
  allow_clone: boolean;
  auto_submit: boolean;
  daisy_exclude_old_levels: boolean;
  daisy_submit_response: boolean;
  fully_automated_form_attachment: boolean;
  fully_automated_form_reference: boolean;
}

export interface DataramaRequest {
  name?: string;
  report_format?: string;
  data_filter_query?: string;
  jmespath?: string;
  disagreements?: boolean;
  consensus_filter?: string;
  show_evidence?: boolean;
  show_previous_versions?: boolean;
  audited?: boolean;
  aggregate_projects?: boolean;
}
