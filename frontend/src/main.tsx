import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import "./index.css";
import { AuthProvider, useAuth } from "./auth";
import { Layout } from "./Layout";
import { Login } from "./pages/Login";
import { Register } from "./pages/Register";
import { OAuthComplete } from "./pages/OAuthComplete";
import { Dashboard } from "./pages/Dashboard";
import { Applications } from "./pages/Applications";
import { Deployments } from "./pages/Deployments";
import { Pipelines } from "./pages/Pipelines";
import { Monitoring } from "./pages/Monitoring";
import { Incidents } from "./pages/Incidents";
import { Security } from "./pages/Security";
import { Copilot } from "./pages/Copilot";
import { SettingsPage } from "./pages/Settings";
import { UsersPage } from "./pages/Users";

function Protected({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="min-h-screen flex items-center justify-center">Loading...</div>;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/oauth/complete" element={<OAuthComplete />} />
      <Route path="/" element={<Protected><Layout /></Protected>}>
        <Route index element={<Dashboard />} />
        <Route path="applications" element={<Applications />} />
        <Route path="deployments" element={<Deployments />} />
        <Route path="pipelines" element={<Pipelines />} />
        <Route path="monitoring" element={<Monitoring />} />
        <Route path="incidents" element={<Incidents />} />
        <Route path="security" element={<Security />} />
        <Route path="copilot" element={<Copilot />} />
        <Route path="settings" element={<SettingsPage />} />
        <Route path="users" element={<UsersPage />} />
      </Route>
    </Routes>
  );
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <AuthProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AuthProvider>
  </React.StrictMode>
);
