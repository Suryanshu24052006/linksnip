import { useState } from "react";
import { shorten } from "../api";

export default function CreateLink({ onCreated }) {
  const [url, setUrl] = useState("");
  const [alias, setAlias] = useState("");
  const [showAlias, setShowAlias] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setError("");
    if (!url.trim()) return;
    setBusy(true);
    try {
      const link = await shorten(url.trim(), showAlias ? alias.trim() || undefined : undefined);
      setUrl("");
      setAlias("");
      onCreated(link);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="create">
      <div className="create__row">
        <input
          className="create__input"
          type="url"
          placeholder="Paste a long URL…"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && submit()}
        />
        <button className="btn btn--primary" onClick={submit} disabled={busy}>
          {busy ? "Snipping…" : "Shorten"}
        </button>
      </div>

      <div className="create__meta">
        <label className="create__toggle">
          <input type="checkbox" checked={showAlias} onChange={(e) => setShowAlias(e.target.checked)} />
          Custom alias
        </label>
        {showAlias && (
          <input
            className="create__alias"
            placeholder="my-link"
            value={alias}
            onChange={(e) => setAlias(e.target.value)}
          />
        )}
      </div>

      {error && <div className="banner banner--error">{error}</div>}
    </section>
  );
}
