import { useState, type FormEvent } from "react";
import type { LetterExtraction } from "./types";

const TYPE_LABELS: Record<string, string> = {
  residence_permit: "Residence permit (Ausländerbehörde)",
  tax: "Tax office (Finanzamt)",
  health_insurance: "Health insurance (Krankenkasse)",
  broadcast_fee: "Broadcast fee (Rundfunkbeitrag)",
  university: "University",
  other: "Other",
  unknown: "Could not classify",
};

export function App() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<LetterExtraction | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) return;
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      const body = new FormData();
      body.append("file", file);
      const response = await fetch("/api/letters/extract", { method: "POST", body });
      if (!response.ok) {
        const detail = await response.json().catch(() => ({}));
        throw new Error(detail.detail ?? `Request failed (${response.status})`);
      }
      setResult((await response.json()) as LetterExtraction);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="container">
      <h1>Amt-Pilot</h1>
      <p className="lede">
        Upload a German official letter. Amt-Pilot reads it locally and shows the key facts.
        This is information, not legal advice. For decisions, contact the issuing office.
      </p>

      <form onSubmit={onSubmit} className="upload">
        <input
          type="file"
          accept="application/pdf"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
        <button type="submit" disabled={!file || busy}>
          {busy ? "Reading letter…" : "Read letter"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <section className="result" aria-label="Extraction result">
          <dl>
            <dt>Sender</dt>
            <dd>{result.sender ?? "Not found"}</dd>
            <dt>Type</dt>
            <dd>{TYPE_LABELS[result.letter_type] ?? result.letter_type}</dd>
            <dt>Deadline</dt>
            <dd>{result.deadline ?? "Not found"}</dd>
            <dt>Amounts</dt>
            <dd>
              {result.amounts.length
                ? result.amounts.map((a) => `${a.value.toFixed(2)} ${a.currency}`).join(", ")
                : "None found"}
            </dd>
            <dt>Reference number</dt>
            <dd>{result.reference_number ?? "Not found"}</dd>
          </dl>
          <p className="note">
            Read from {result.page_count} page(s) via {result.text_source}. The letter was not stored.
          </p>
        </section>
      )}
    </main>
  );
}
