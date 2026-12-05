import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { errText } from "../api/api";
import Notice from "../components/Notice";
import { HOME, useAuth } from "../context/AuthContext";

export default function Login() {
  const { user, login } = useAuth();
  const nav = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to={HOME[user.role] || "/"} replace />;

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const me = await login(username, password);
      nav(HOME[me.role] || "/", { replace: true });
    } catch (err) {
      setError(err.response?.status === 401 ? "Wrong username or password." : errText(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="login">
      <form onSubmit={submit} className="panel">
        <h1>Hospital Management System</h1>
        <p className="muted">Sign in with your own employee account.</p>
        <Notice>{error}</Notice>
        <label>Username<input value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" required autoFocus /></label>
        <label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required /></label>
        <button disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
      </form>
    </div>
  );
}
