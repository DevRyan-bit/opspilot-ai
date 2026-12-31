import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { Activity, AlertTriangle, Bot, Boxes, Gauge, LayoutDashboard, LogOut, ScrollText, Settings, ShieldCheck, Users } from "lucide-react";
import { useAuth } from "./auth";

const nav = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/applications", label: "Applications", icon: Boxes },
  { to: "/deployments", label: "Deployments", icon: Activity },
  { to: "/pipelines", label: "Pipelines", icon: ScrollText },
  { to: "/monitoring", label: "Monitoring", icon: Gauge },
  { to: "/incidents", label: "Incidents", icon: AlertTriangle },
  { to: "/security", label: "Security", icon: ShieldCheck },
  { to: "/copilot", label: "OpsPilot Copilot", icon: Bot },
  { to: "/users", label: "Users", icon: Users, admin: true },
  { to: "/settings", label: "Settings", icon: Settings },
];

export function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  return (
    <div className="min-h-screen flex bg-bg">
      <aside className="w-64 border-r border-gray-800 p-4 flex flex-col gap-2 sticky top-0 h-screen">
        <Link to="/" className="text-xl font-semibold mb-4">OpsPilot AI</Link>
        <nav className="flex-1 space-y-1">
          {nav.filter(i => !i.admin || user?.role === "admin").map((i) => {
            const Icon = i.icon;
            return (
              <NavLink key={i.to} to={i.to} end={i.to === "/"}
                className={({ isActive }) => `flex items-center gap-2 px-3 py-2 rounded-lg text-sm ${isActive ? "bg-bg-muted text-white" : "text-gray-400 hover:bg-bg-muted hover:text-white"}`}>
                <Icon size={16} /> {i.label}
              </NavLink>
            );
          })}
        </nav>
        <div className="border-t border-gray-800 pt-3 text-sm">
          <div className="text-gray-300">{user?.username}</div>
          <div className="text-gray-500 mb-2">{user?.role}</div>
          <button className="btn-secondary w-full" onClick={() => { logout(); navigate("/login"); }}><LogOut size={14}/> Logout</button>
        </div>
      </aside>
      <main className="flex-1 p-6 overflow-auto"><Outlet /></main>
    </div>
  );
}
