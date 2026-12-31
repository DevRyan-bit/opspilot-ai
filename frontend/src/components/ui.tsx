import React from "react";

export function Page({ title, actions, children }: { title: string; actions?: React.ReactNode; children: React.ReactNode }) {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">{title}</h1>
        {actions}
      </div>
      {children}
    </div>
  );
}

export function StatCard({ label, value, hint }: { label: string; value: React.ReactNode; hint?: string }) {
  return (
    <div className="card">
      <div className="text-sm text-gray-400">{label}</div>
      <div className="text-2xl font-semibold mt-1">{value}</div>
      {hint && <div className="text-xs text-gray-500 mt-1">{hint}</div>}
    </div>
  );
}

export function Badge({ status }: { status: string }) {
  const s = String(status || "").toLowerCase();
  const cls = s.includes("success") || s === "ok" || s === "up" || s === "resolved" ? "bg-green-900/40 text-green-300" :
    s.includes("fail") || s === "critical" || s === "high" || s === "down" || s === "open" ? "bg-red-900/40 text-red-300" :
    s.includes("run") || s === "pending" || s === "acknowledged" || s === "warning" || s === "queued" ? "bg-amber-900/40 text-amber-300" :
    "bg-gray-800 text-gray-300";
  return <span className={`badge ${cls}`}>{String(status)}</span>;
}

export function Empty({ message }: { message: string }) {
  return <div className="card text-gray-400 text-sm">{message}</div>;
}

export function ErrorMsg({ message }: { message: string }) {
  return <div className="card border-red-900/50 text-red-300 text-sm">{message}</div>;
}
