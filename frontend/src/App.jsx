import { useState } from "react";

const API_BASE = import.meta.env.VITE_API_URL || "";

const DEMOS = [
  "I feel overwhelmed and exhausted",
  "I can't focus anymore",
  "I'm doing great today",
  "I feel anxious about my workload",
  "Everything feels under control",
];

export default function App() {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const url = `${API_BASE}/analyze`;
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setError("AI analysis failed. Please try again.");
        return;
      }
      setResult(data);
    } catch {
      setError("AI analysis failed. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <header className="header">
        <h1 className="title">Stress Analysis</h1>
        <p className="subtitle">Share how you&apos;re feeling — get a quick, supportive read.</p>
      </header>

      <main className="card">
        <form onSubmit={handleSubmit} className="form">
          <label className="label" htmlFor="input">
            Your message
          </label>
          <textarea
            id="input"
            className="textarea"
            rows={5}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Type something here..."
            disabled={loading}
            required
          />
          <div className="demos">
            <span className="demos-label">Quick fill</span>
            <div className="demo-buttons">
              {DEMOS.map((demo) => (
                <button
                  key={demo}
                  type="button"
                  className="btn btn-ghost"
                  disabled={loading}
                  onClick={() => setText(demo)}
                >
                  {demo}
                </button>
              ))}
            </div>
          </div>
          <button type="submit" className="btn btn-primary" disabled={loading || !text.trim()}>
            {loading ? "Analyzing…" : "Analyze"}
          </button>
        </form>

        {loading && (
          <div className="state state-loading" aria-live="polite">
            Analyzing your input…
          </div>
        )}

        {error && (
          <div className="state state-error" role="alert">
            {error}
          </div>
        )}

        {result && !loading && (
          <section className="output" aria-live="polite">
            <h2 className="output-title">Results</h2>
            <dl className="output-grid">
              <dt>Emotion</dt>
              <dd>{result.emotion}</dd>
              <dt>Stress level</dt>
              <dd>
                <span className={`pill pill-${result.stress_level}`}>{result.stress_level}</span>
              </dd>
              <dt>Explanation</dt>
              <dd>{result.explanation}</dd>
              <dt>Recommendations</dt>
              <dd>
                <ul className="rec-list">
                  {result.recommendations.map((r, i) => (
                    <li key={i}>{r}</li>
                  ))}
                </ul>
              </dd>
            </dl>
          </section>
        )}
      </main>
    </div>
  );
}
