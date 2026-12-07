// Clean-room TypeScript types inferred from public EPPI-Reviewer docs & V6.18.1.0 release notes (`[doc SRC-001]`..`[doc SRC-005]`)
export type CodeType = "include" | "exclude" | "selectable" | "admin" | "outcome";

export interface CodeNode {
  id: number;
  tool_id: number;
  parent_code_id: number | null;
  label: string;
  code_type: CodeType;
  is_radio: boolean; // V6.18.1.0: forbidden if code_type === "admin"
}

export interface SubscriptionSummary {
  user_fee_gbp_per_month: 10;
  shareable_review_fee_gbp_per_month: 35;
  uk_vat_rate: 0.2;
  read_only_when_expired: boolean;
}

export type SupportedLlmV618 =
  | "GPT 5.6 terra"
  | "GPT 5.6 luna"
  | "Claude Fable 5"
  | "Claude Haiku 4.5"
  | "Llama 3.3";
