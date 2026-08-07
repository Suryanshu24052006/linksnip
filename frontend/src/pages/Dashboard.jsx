import { useEffect, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import CreateLink from "../components/CreateLink.jsx";
import LinkRow from "../components/LinkRow.jsx";
import { listLinks, deleteLink } from "../api";
import { useAuth } from "../context/AuthContext.jsx";

export default function Dashboard({ onOpenStats }) {
  const { logout } = useAuth();
  const [links, setLinks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = async () => {
    try {
      setLinks(await listLinks());
    } catch (e) {
      if (String(e.message).includes("401")) logout();
      else setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); /* eslint-disable-next-line */ }, []);

  const handleCreated = (link) => setLinks((prev) => [link, ...prev]);

  const handleDelete = async (link) => {
    setLinks((prev) => prev.filter((l) => l.code !== link.code)); // optimistic
    try {
      await deleteLink(link.code);
    } catch (e) {
      setError(e.message);
      load();
    }
  };

  const totalClicks = links.reduce((s, l) => s + l.click_count, 0);

  return (
    <div className="app">
      <Navbar />
      <main className="board">
        <CreateLink onCreated={handleCreated} />

        {error && <div className="banner banner--error">{error}</div>}

        <div className="board__stats">
          <div className="stat"><span className="stat__num">{links.length}</span><span className="stat__label">links</span></div>
          <div className="stat"><span className="stat__num">{totalClicks}</span><span className="stat__label">total clicks</span></div>
        </div>

        {loading ? (
          <div className="empty">Loading…</div>
        ) : links.length === 0 ? (
          <div className="empty">No links yet — paste a URL above to create your first.</div>
        ) : (
          <div className="linklist">
            {links.map((l) => (
              <LinkRow key={l.code} link={l} onStats={onOpenStats} onDelete={handleDelete} />
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
