import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { SocialLogin } from "../components/SocialLogin";

export function Register() {
  const { register } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    if (password.length < 8) { setError("Password must be at least 8 characters."); return; }
    setLoading(true);
    try { await register(email, username, password); nav("/"); }
    catch (err: any) { setError(err.message || "Registration failed"); }
    finally { setLoading(false); }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <form onSubmit={onSubmit} className="card w-full max-w-md space-y-4">
        <h1 className="text-2xl font-semibold">Create account</h1>
        <p className="text-sm text-gray-400">First registered user becomes admin in local bootstrap.</p>
        {error && <div className="text-red-400 text-sm">{error}</div>}
        <div><label className="label">Email</label><input className="input" type="email" value={email} onChange={e=>setEmail(e.target.value)} required /></div>
        <div><label className="label">Username</label><input className="input" value={username} onChange={e=>setUsername(e.target.value)} minLength={3} required /></div>
        <div><label className="label">Password</label><input className="input" type="password" value={password} onChange={e=>setPassword(e.target.value)} minLength={8} required /></div>
        <button className="btn-primary w-full" disabled={loading}>{loading ? "Creating..." : "Register"}</button>
        <SocialLogin />
        <p className="text-sm text-gray-400">Have an account? <Link to="/login" className="text-blue-400">Sign in</Link></p>
      </form>
    </div>
  );
}
