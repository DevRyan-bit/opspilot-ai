import React, { createContext, useContext, useEffect, useState } from "react";
import { api } from "./api";

export type User = { id: string; email: string; username: string; role: string; is_active: boolean };

type AuthCtx = {
  user: User | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  completeOAuth: () => Promise<void>;
  register: (email: string, username: string, password: string) => Promise<void>;
  logout: () => void;
  refresh: () => Promise<void>;
};

const Ctx = createContext<AuthCtx>(null!);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  async function refresh() {
    const token = localStorage.getItem("access_token");
    if (!token) { setUser(null); setLoading(false); return; }
    try {
      const me = await api.get<User>("/auth/me");
      setUser(me);
    } catch {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { refresh(); }, []);

  type Tokens = { access_token: string; refresh_token: string };

  async function store(t: Tokens) {
    localStorage.setItem("access_token", t.access_token);
    localStorage.setItem("refresh_token", t.refresh_token);
    await refresh();
  }

  async function login(username: string, password: string) {
    await store(await api.post<Tokens>("/auth/login", { username, password }));
  }

  async function completeOAuth() {
    await store(await api.post<Tokens>("/auth/oauth/complete"));
  }

  async function register(email: string, username: string, password: string) {
    await api.post("/auth/register", { email, username, password });
    await login(username, password);
  }

  function logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setUser(null);
  }

  return <Ctx.Provider value={{ user, loading, login, completeOAuth, register, logout, refresh }}>{children}</Ctx.Provider>;
}

export function useAuth() { return useContext(Ctx); }
