// Minimal area chart drawn as raw SVG — no chart library. Expects
// data = [{ date, clicks }]. Renders an area path plus a baseline.
export default function LineChart({ data, height = 180 }) {
  const width = 640;
  const pad = { top: 16, right: 16, bottom: 28, left: 32 };

  if (!data || data.length === 0) {
    return <div className="chart-empty">No clicks yet.</div>;
  }

  const w = width - pad.left - pad.right;
  const h = height - pad.top - pad.bottom;
  const maxY = Math.max(1, ...data.map((d) => d.clicks));
  const stepX = data.length > 1 ? w / (data.length - 1) : 0;

  const x = (i) => pad.left + i * stepX;
  const y = (v) => pad.top + h - (v / maxY) * h;

  const line = data.map((d, i) => `${i === 0 ? "M" : "L"} ${x(i)} ${y(d.clicks)}`).join(" ");
  const area = `${line} L ${x(data.length - 1)} ${pad.top + h} L ${x(0)} ${pad.top + h} Z`;

  // Show at most ~6 date labels to avoid crowding.
  const labelEvery = Math.ceil(data.length / 6);

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="chart" role="img" aria-label="Clicks over time">
      {/* y gridlines */}
      {[0, 0.5, 1].map((f) => (
        <line
          key={f}
          x1={pad.left}
          x2={width - pad.right}
          y1={pad.top + h - f * h}
          y2={pad.top + h - f * h}
          className="chart__grid"
        />
      ))}
      <path d={area} className="chart__area" />
      <path d={line} className="chart__line" fill="none" />
      {data.map((d, i) => (
        <circle key={i} cx={x(i)} cy={y(d.clicks)} r="2.5" className="chart__dot" />
      ))}
      {data.map((d, i) =>
        i % labelEvery === 0 ? (
          <text key={i} x={x(i)} y={height - 8} className="chart__xlabel" textAnchor="middle">
            {d.date.slice(5)}
          </text>
        ) : null
      )}
      <text x={pad.left - 6} y={pad.top + 4} className="chart__ylabel" textAnchor="end">
        {maxY}
      </text>
    </svg>
  );
}
