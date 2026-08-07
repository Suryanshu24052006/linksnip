import { useEffect, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import LineChart from "../components/LineChart.jsx";
import BarChart from "../components/BarChart.jsx";
import { linkStats } from "../api";

export default function Analytics({ code, onBack }) {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    linkStats(code).then(setStats).catch((e) => setError(e.message));
  }, [code]);

  return (
    <div className="app">
      <Navbar right={<button className="btn btn--ghost" onClick={onBack}>← Back</button>} />
      <main className="board">
        {error && <div className="banner banner--error">{error}</div>}
        {!stats ? (
          <div className="empty">Loading analytics…</div>
        ) : (
          <>
            <div className="analytics__head">
              <div>
                <a className="analytics__short" href={stats.short_url} target="_blank" rel="noreferrer">
                  /{stats.code}
                </a>
                <div className="analytics__target">{stats.target_url}</div>
              </div>
              <div className="stat stat--big">
                <span className="stat__num">{stats.total_clicks}</span>
                <span className="stat__label">total clicks</span>
              </div>
            </div>

            <section className="panel">
              <h3 className="panel__title">Clicks over time</h3>
              <LineChart data={stats.clicks_over_time} />
            </section>

            <div className="panel-grid">
              <section className="panel">
                <h3 className="panel__title">Top referrers</h3>
                <BarChart data={stats.top_referrers} />
              </section>
              <section className="panel">
                <h3 className="panel__title">Browsers</h3>
                <BarChart data={stats.browsers} />
              </section>
            </div>
          </>
        )}
      </main>
    </div>
  );
}
