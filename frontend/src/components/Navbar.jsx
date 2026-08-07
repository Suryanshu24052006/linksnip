import { useAuth } from "../context/AuthContext.jsx";

export default function Navbar({ right }) {
  const { logout } = useAuth();
  return (
    <header className="nav">
      <div className="nav__brand">
        Link<span className="nav__brand-accent">Snip</span>
      </div>
      <div className="nav__right">
        {right}
        <button className="btn btn--ghost" onClick={logout}>Log out</button>
      </div>
    </header>
  );
}
