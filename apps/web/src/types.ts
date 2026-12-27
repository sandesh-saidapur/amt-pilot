// Mirrors docai/amt_docai/schema.py (LetterExtraction) and knowledge/amt_knowledge/explain.py (Explanation).
export type LetterType =
  | "residence_permit"
  | "tax"
  | "health_insurance"
  | "broadcast_fee"
  | "university"
  | "other"
  | "unknown";

export interface Amount {
  value: number;
  currency: string;
}

export interface LetterExtraction {
  sender: string | null;
  letter_type: LetterType;
  deadline: string | null;
  amounts: Amount[];
  reference_number: string | null;
  language: string;
  page_count: number;
  text_source: string;
}

export interface SourceRef {
  number: number;
  title: string;
  url: string;
  authority: string;
  retrieved: string;
}

export interface ActionItem {
  text: string;
  due_date: string | null;
}

export interface Explanation {
  summary: string;
  deadline_note: string | null;
  official_info: string[];
  citations: SourceRef[];
  no_source_note: string | null;
  checklist: ActionItem[];
  disclaimer: string;
}
