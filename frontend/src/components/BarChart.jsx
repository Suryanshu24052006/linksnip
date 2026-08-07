// Horizontal bar list for categorical breakdowns (referrers, browsers).
// Expects data = [{ label, clicks }]. Pure CSS bars, no SVG needed.
export default function BarChart({ data }) {
  if (!data || data.length === 0) {
    return <div className="chart-empty">No data yet.</div>;
  }
  const max = Math.max(1, ...data.map((d) => d.clicks));

  return (
    <ul className="bars">
      {data.map((d) => (
        <li key={d.label} className="bars__row">
          <span className="bars__label" title={d.label}>{d.label}</span>
          <span className="bars__track">
            <span className="bars__fill" style={{ width: `${(d.clicks / max) * 100}%` }} />
          </span>
          <span className="bars__value">{d.clicks}</span>
        </li>
      ))}
    </ul>
  );
}
