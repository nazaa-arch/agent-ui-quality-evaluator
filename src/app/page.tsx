import { evaluateContrast } from "@/lib/ui-quality";

const SAMPLE_PAIRS = [
  { label: "Primary Text / Dark Surface", fg: "#f8fafc", bg: "#0f172a" },
  { label: "Muted Caption / Dark Surface", fg: "#94a3b8", bg: "#0f172a" },
  { label: "Low-Contrast Warning Example", fg: "#64748b", bg: "#1e293b" },
];

export default function HomePage() {
  const results = SAMPLE_PAIRS.map((pair) => ({
    ...pair,
    eval: evaluateContrast(pair.fg, pair.bg),
  }));

  return (
    <main style={{ maxWidth: 920, margin: "0 auto", padding: "3rem 1.5rem" }}>
      <h1 style={{ fontSize: "2rem", marginBottom: "0.5rem" }}>
        Agent-Ready Design System &amp; UI Quality Evaluator
      </h1>
      <p style={{ marginBottom: "2rem", opacity: 0.85 }}>
        Enforce CSS design tokens, verify WCAG 2.1 contrast ratios, and block generic AI-slop copy before shipping.
      </p>

      <section aria-label="WCAG Contrast Checks" style={{ display: "grid", gap: "1rem" }}>
        {results.map((item) => (
          <article
            key={item.label}
            style={{
              padding: "1.25rem",
              borderRadius: 12,
              border: "1px solid var(--border-subtle, #334155)",
              background: "var(--surface-card, #1e293b)",
            }}
          >
            <h2 style={{ margin: "0 0 0.5rem", fontSize: "1.1rem" }}>{item.label}</h2>
            <p style={{ margin: 0 }}>
              Ratio: <strong>{item.eval.ratio}:1</strong> — AA Normal:{" "}
              <strong>{item.eval.aaNormal ? "PASS" : "FAIL"}</strong> | AAA:{" "}
              <strong>{item.eval.aaaNormal ? "PASS" : "FAIL"}</strong>
            </p>
          </article>
        ))}
      </section>
    </main>
  );
}
