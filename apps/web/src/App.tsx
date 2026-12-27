import { useState, type FormEvent } from "react";
import type { Explanation } from "./types";

export function App() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<Explanation | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function downloadIcs() {
    if (!file) return;
    setError(null);
    try {
      const body = new FormData();
      body.append("file", file);
      const response = await fetch("/api/letters/deadline.ics", { method: "POST", body });
      if (!response.ok) {
        const detail = await response.json().catch(() => ({}));
        throw new Error(detail.detail ?? `Calendar download failed (${response.status})`);
      }
      const url = URL.createObjectURL(await response.blob());
      const link = document.createElement("a");
      link.href = url;
      link.download = "amt-pilot-deadline.ics";
      link.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    }
  }

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) return;
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      const body = new FormData();
      body.append("file", file);
      const response = await fetch("/api/letters/explain", { method: "POST", body });
      if (!response.ok) {
        const detail = await response.json().catch(() => ({}));
        throw new Error(detail.detail ?? `Request failed (${response.status})`);
      }
      setResult((await response.json()) as Explanation);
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
        Upload a German official letter. Amt-Pilot reads it locally and explains it in English with sources.
        This is information, not legal advice. For decisions, contact the issuing office.
      </p>

      <form onSubmit={onSubmit} className="upload">
        <input
          type="file"
          accept="application/pdf"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
        <button type="submit" disabled={!file || busy}>
          {busy ? "Reading letter…" : "Explain letter"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <section className="result" aria-label="Explanation">
          <p>{result.summary}</p>
          {result.deadline_note && <p><strong>Deadline:</strong> {result.deadline_note}</p>}

          {result.official_info.length > 0 && (
            <>
              <h2>What the official sources say</h2>
              <ul>
                {result.official_info.map((line, i) => (
                  <li key={i}>{line}</li>
                ))}
              </ul>
            </>
          )}

          {result.no_source_note && <p className="warn">{result.no_source_note}</p>}

          {result.checklist.length > 0 && (
            <>
              <h2>Checklist</h2>
              <ul className="checklist">
                {result.checklist.map((item, i) => (
                  <li key={i}>{item.text}</li>
                ))}
              </ul>
              {result.checklist.some((item) => item.due_date) && (
                <button type="button" onClick={downloadIcs}>Add deadline to calendar (.ics)</button>
              )}
            </>
          )}

          {result.citations.length > 0 && (
            <>
              <h2>Sources</h2>
              <ol className="sources">
                {result.citations.map((c) => (
                  <li key={c.number}>
                    <a href={c.url} target="_blank" rel="noreferrer">{c.title}</a>
                    <span className="meta"> · {c.authority} · retrieved {c.retrieved}</span>
                  </li>
                ))}
              </ol>
            </>
          )}

          <p className="note">{result.disclaimer} The letter was not stored.</p>
        </section>
      )}
    </main>
  );
}
