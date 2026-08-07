import { useState } from "react";

export default function LinkRow({ link, onStats, onDelete }) {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(link.short_url);
      setCopied(true);
      setTimeout(() => setCopied(false), 1200);
    } catch {
      // clipboard may be blocked on http; ignore
    }
  };

  return (
    <div className="linkrow">
      <div className="linkrow__main">
        <a className="linkrow__short" href={link.short_url} target="_blank" rel="noreferrer">
          /{link.code}
        </a>
        <span className="linkrow__target" title={link.target_url}>{link.target_url}</span>
      </div>

      <div className="linkrow__meta">
        <span className="linkrow__clicks">{link.click_count} clicks</span>
        <button className="btn btn--ghost btn--sm" onClick={copy}>{copied ? "Copied" : "Copy"}</button>
        <button className="btn btn--ghost btn--sm" onClick={() => onStats(link.code)}>Stats</button>
        <button className="icon-btn icon-btn--danger" onClick={() => onDelete(link)} title="Delete">✕</button>
      </div>
    </div>
  );
}
