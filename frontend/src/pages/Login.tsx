import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { SocialLogin } from "../components/SocialLogin";

export function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [canRegister, setCanRegister] = useState(false);

  useEffect(() => { api.get<{ open: boolean }>("/auth/registration").then(r => setCanRegister(r.open)).catch(() => {}); }, []);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(""); setLoading(true);
    try { await login(username, password); nav("/"); }
    catch (err: any) { setError(err.message || "Login failed"); }
    finally { setLoading(false); }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <form onSubmit={onSubmit} className="card w-full max-w-md space-y-4">
        <h1 className="text-2xl font-semibold">Sign in to OpsPilot AI</h1>
        {error && <div className="text-red-400 text-sm">{error}</div>}
        <div><label className="label">Username</label><input className="input" value={username} onChange={e=>setUsername(e.target.value)} required /></div>
        <div><label className="label">Password</label><input className="input" type="password" value={password} onChange={e=>setPassword(e.target.value)} required /></div>
        <button className="btn-primary w-full" disabled={loading}>{loading ? "Signing in..." : "Sign in"}</button>
        <SocialLogin />
        {canRegister && <p className="text-sm text-gray-400">No account? <Link to="/register" className="text-blue-400">Register</Link></p>}
      </form>
    </div>
  );
}
