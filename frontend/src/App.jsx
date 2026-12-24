import { useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8007";

export default function App() {
  const [company, setCompany] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  async function submit(e) {
    e.preventDefault();
    if (!company.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await fetch(`${API}/api/find-competitors`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ company }),
      });
      const data = await res.json();
      if (!res.ok || data.error) throw new Error(data.error || "Request failed");
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 900, margin: "40px auto", padding: "0 20px", fontFamily: "system-ui, sans-serif" }}>
      <h1>Competitor Finder</h1>
      <p>Enter a company name to discover its competitors.</p>

      <details style={{ marginBottom: 24 }}>
        <summary style={{ cursor: "pointer", fontWeight: 600 }}>View agent workflow graph</summary>
        <img
          src={`${API}/api/graph`}
          alt="LangGraph workflow"
          style={{ maxWidth: "100%", marginTop: 12, border: "1px solid #ddd", borderRadius: 8 }}
        />
      </details>
      <form onSubmit={submit} style={{ display: "flex", gap: 8, marginBottom: 24 }}>
        <input
          value={company}
          onChange={(e) => setCompany(e.target.value)}
          placeholder="e.g. Stripe"
          style={{ flex: 1, padding: 10, fontSize: 16 }}
        />
        <button type="submit" disabled={loading} style={{ padding: "10px 20px", fontSize: 16 }}>
          {loading ? "Searching..." : "Find Competitors"}
        </button>
      </form>

      {error && <div style={{ color: "red", marginBottom: 16 }}>{error}</div>}

      {result && (
        <div>
          <h2>{result.company}</h2>
          {result.industry && <p><strong>Industry:</strong> {result.industry}</p>}
          {result.products && <p><strong>Products:</strong> {result.products}</p>}
          {result.company_info && <p>{result.company_info}</p>}

          <h3>Competitors</h3>
          <div style={{ display: "grid", gap: 12 }}>
            {result.competitors.map((c, i) => (
              <div key={i} style={{ border: "1px solid #ddd", borderRadius: 8, padding: 12 }}>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <strong>{c.name}</strong>
                  <span>Score: {c.score}/10</span>
                </div>
                {c.website && <div><a href={c.website} target="_blank" rel="noreferrer">{c.website}</a></div>}
                {c.description && <p style={{ margin: "6px 0" }}>{c.description}</p>}
                {c.reason && <p style={{ margin: 0, color: "#555", fontSize: 14 }}>{c.reason}</p>}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}