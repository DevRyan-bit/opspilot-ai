import { useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

export function OAuthComplete() {
  const { completeOAuth } = useAuth();
  const nav = useNavigate();
  const started = useRef(false); // the sign-in can be completed only once; React's strict mode runs effects twice

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    completeOAuth().then(() => nav("/", { replace: true }), () => nav("/login?oauth_error=expired", { replace: true }));
  });

  return <div className="min-h-screen flex items-center justify-center">Signing in...</div>;
}
