import { useState } from "react";
import { login as apiLogin } from "../api";
import { useAuth } from "../context/AuthContext.jsx";

export default function Login({ onSwitch }) {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setError("");
    setBusy(true);
    try {
      const { access_token } = await apiLogin(email, password);
      login(access_token);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth">
      <div className="auth__card">
        <div className="auth__brand">Link<span className="nav__brand-accent">Snip</span></div>
        <p className="auth__tagline">Short links, real analytics.</p>

        <label className="field"><span>Email</span>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label className="field"><span>Password</span>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && submit()} />
        </label>

        {error && <div className="auth__error">{error}</div>}

        <button className="btn btn--primary btn--block" onClick={submit} disabled={busy}>
          {busy ? "Signing in…" : "Sign in"}
        </button>
        <p className="auth__switch">New here? <button className="link" onClick={onSwitch}>Create an account</button></p>
      </div>
    </div>
  );
}
