// Mirrors docai/amt_docai/schema.py (LetterExtraction).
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
