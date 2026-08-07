import { useState } from "react";
import { signup as apiSignup, login as apiLogin } from "../api";
import { useAuth } from "../context/AuthContext.jsx";

export default function Signup({ onSwitch }) {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setError("");
    if (password.length < 6) { setError("Password must be at least 6 characters."); return; }
    setBusy(true);
    try {
      await apiSignup(email, password);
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
        <p className="auth__tagline">Create an account to start shortening.</p>

        <label className="field"><span>Email</span>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label className="field"><span>Password</span>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && submit()} />
        </label>

        {error && <div className="auth__error">{error}</div>}

        <button className="btn btn--primary btn--block" onClick={submit} disabled={busy}>
          {busy ? "Creating…" : "Create account"}
        </button>
        <p className="auth__switch">Have an account? <button className="link" onClick={onSwitch}>Sign in</button></p>
      </div>
    </div>
  );
}
