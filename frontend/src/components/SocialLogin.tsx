import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../api";

type Provider = { id: string; name: string };

const ERRORS: Record<string, string> = {
  cancelled: "Sign-in was cancelled.",
  expired: "That sign-in expired. Please try again.",
  provider_error: "The provider could not complete the sign-in. Please try again.",
  no_email: "That account has no verified email address we can use.",
  email_exists: "An account with this email already exists. Sign in with your password, then connect this provider in Settings.",
  in_use: "That account is already connected to another user.",
  already_connected: "You have already connected a different account from this provider.",
  closed: "Registration is closed. Ask an administrator for an account, then connect this provider in Settings.",
  inactive: "This account has been deactivated.",
};

const ICONS: Record<string, React.ReactNode> = {
  google: <>
    <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.27-4.74 3.27-8.1z" />
    <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84A11 11 0 0 0 12 23z" />
    <path fill="#FBBC05" d="M5.84 14.1a6.6 6.6 0 0 1 0-4.2V7.06H2.18a11 11 0 0 0 0 9.88z" />
    <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15A10.97 10.97 0 0 0 2.18 7.06L5.84 9.9C6.71 7.3 9.14 5.38 12 5.38z" />
  </>,
  github: <path fill="currentColor" d="M12 .3a12 12 0 0 0-3.8 23.38c.6.12.83-.26.83-.57L9 21.07c-3.34.72-4.04-1.61-4.04-1.61-.55-1.39-1.34-1.76-1.34-1.76-1.08-.74.09-.73.09-.73 1.2.09 1.83 1.24 1.83 1.24 1.08 1.83 2.81 1.3 3.5 1 .1-.78.42-1.31.76-1.61-2.67-.3-5.47-1.33-5.47-5.93 0-1.31.47-2.38 1.24-3.22-.14-.3-.54-1.52.1-3.18 0 0 1-.32 3.3 1.23a11.5 11.5 0 0 1 6 0c2.28-1.55 3.29-1.23 3.29-1.23.64 1.66.24 2.88.12 3.18a4.65 4.65 0 0 1 1.23 3.22c0 4.61-2.8 5.63-5.48 5.92.42.36.81 1.1.81 2.22l-.01 3.29c0 .31.2.69.82.57A12 12 0 0 0 12 .3" />,
  bitbucket: <path fill="#2684FF" d="M.78 1.21a.77.77 0 0 0-.77.9l3.26 19.8c.09.5.52.87 1.03.88h15.65a.77.77 0 0 0 .77-.65l3.27-20.03a.77.77 0 0 0-.77-.89zM14.52 15.53h-5L8.17 8.47h7.56z" />,
  microsoft: <>
    <path fill="#F25022" d="M1 1h10.5v10.5H1z" /><path fill="#7FBA00" d="M12.5 1H23v10.5H12.5z" />
    <path fill="#00A4EF" d="M1 12.5h10.5V23H1z" /><path fill="#FFB900" d="M12.5 12.5H23V23H12.5z" />
  </>,
};

function Icon({ id }: { id: string }) {
  return <svg viewBox="0 0 24 24" className="h-5 w-5" aria-hidden="true">{ICONS[id]}</svg>;
}

function useProviders(action: "start" | "connect") {
  const [params] = useSearchParams();
  const code = params.get("oauth_error");
  const [providers, setProviders] = useState<Provider[]>([]);
  const [error, setError] = useState(code ? ERRORS[code] || ERRORS.provider_error : "");

  useEffect(() => { api.get<Provider[]>("/auth/oauth/providers").then(setProviders).catch(() => {}); }, []);

  async function go(id: string) {
    setError("");
    try { window.location.assign((await api.post<{ url: string }>(`/auth/oauth/${id}/${action}`)).url); }
    catch (err: any) { setError(err.message); }
  }
  return { providers, error, go };
}

export function SocialLogin() {
  const { providers, error, go } = useProviders("start");
  return (
    <>
      {error && <div role="alert" className="text-red-400 text-sm">{error}</div>}
      {providers.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center gap-3 text-xs text-gray-400">
            <span className="h-px flex-1 bg-gray-800" />or<span className="h-px flex-1 bg-gray-800" />
          </div>
          <div className="grid gap-2 sm:grid-cols-2">
            {providers.map(p => (
              <button key={p.id} type="button" className="btn-secondary" onClick={() => go(p.id)}
                aria-label={p.id === "microsoft" ? "Continue with Microsoft or Outlook" : `Continue with ${p.name}`}>
                <Icon id={p.id} />{p.id === "microsoft" ? "Outlook" : p.name}
              </button>
            ))}
          </div>
        </div>
      )}
    </>
  );
}

export function ConnectedAccounts() {
  const { providers, error, go } = useProviders("connect");
  const [connected, setConnected] = useState<string[]>([]);
  useEffect(() => { api.get<string[]>("/auth/oauth/connected").then(setConnected).catch(() => {}); }, []);
  if (providers.length === 0) return null;
  return (
    <div className="card space-y-3 text-sm">
      <h2 className="font-semibold">Sign-in accounts</h2>
      <p className="text-gray-400">Connect an account to sign in with it instead of your password.</p>
      {error && <div role="alert" className="text-red-400">{error}</div>}
      {providers.map(p => (
        <div key={p.id} className="flex items-center gap-3">
          <Icon id={p.id} /><span className="flex-1">{p.name}</span>
          {connected.includes(p.id)
            ? <span className="text-green-300">Connected</span>
            : <button className="btn-secondary" onClick={() => go(p.id)}>Connect</button>}
        </div>
      ))}
    </div>
  );
}
