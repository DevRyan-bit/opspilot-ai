import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page, StatCard } from "../components/ui";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export function Dashboard() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  useEffect(() => { api.get("/dashboard/stats").then(setData).catch(e=>setError(e.message)).finally(()=>setLoading(false)); }, []);
  if (loading) return <Page title="Dashboard"><div className="card">Loading dashboard...</div></Page>;
  if (error) return <Page title="Dashboard"><ErrorMsg message={error} /></Page>;
  const k = data?.kpis || {};
  const chart = [
    { name: "Success", value: k.successful_deployments || 0 },
    { name: "Failed", value: k.failed_deployments || 0 },
    { name: "Pipelines OK", value: k.pipeline_success || 0 },
    { name: "Incidents", value: k.active_incidents || 0 },
  ];
  return (
    <Page title="Dashboard">
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <StatCard label="Applications" value={k.total_applications ?? 0} />
        <StatCard label="Successful Deployments" value={k.successful_deployments ?? 0} />
        <StatCard label="Failed Deployments" value={k.failed_deployments ?? 0} />
        <StatCard label="Success Rate" value={k.deployment_success_rate != null ? `${k.deployment_success_rate}%` : "N/A"} />
        <StatCard label="Active Incidents" value={k.active_incidents ?? 0} />
        <StatCard label="Pipeline Executions" value={k.pipeline_executions ?? 0} />
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card">
          <h2 className="font-semibold mb-2">Activity Overview</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chart}><CartesianGrid stroke="#374151" /><XAxis dataKey="name" stroke="#9ca3af"/><YAxis stroke="#9ca3af"/><Tooltip/><Bar dataKey="value" fill="#3b82f6" /></BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-xs text-gray-500 mt-2">Data source: {data?.data_source}. Infrastructure metrics require connected Prometheus/Grafana stack.</p>
        </div>
        <div className="card">
          <h2 className="font-semibold mb-2">Infrastructure Health</h2>
          <div className="text-sm text-gray-300">Status: <Badge status={data?.infrastructure_health?.status || "unknown"} /></div>
          <p className="text-sm text-gray-400 mt-2">{data?.infrastructure_health?.message}</p>
          <h3 className="font-semibold mt-4 mb-2">Recent Security Scans</h3>
          {(!data?.security_scan_summaries?.length) ? <Empty message="No security scans recorded yet." /> : (
            <ul className="space-y-2 text-sm">{data.security_scan_summaries.map((s:any,i:number)=>(<li key={i} className="flex justify-between border-b border-gray-800 pb-1"><span>{s.tool}</span><span className="text-gray-400">C:{s.critical} H:{s.high} M:{s.medium} <Badge status={s.status}/></span></li>))}</ul>
          )}
        </div>
      </div>
      <div className="card">
        <h2 className="font-semibold mb-2">Recent Deployment Activity</h2>
        {(!data?.recent_deployment_activity?.length) ? <Empty message="No deployments yet." /> : (
          <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">ID</th><th className="text-left">Environment</th><th className="text-left">Image</th><th className="text-left">Status</th><th className="text-left">Created</th></tr></thead>
          <tbody>{data.recent_deployment_activity.map((d:any)=>(<tr key={d.id} className="border-t border-gray-800"><td className="py-2 font-mono text-xs">{d.id.slice(0,8)}</td><td>{d.environment}</td><td>{d.image_tag||"-"}</td><td><Badge status={d.status}/></td><td className="text-gray-400">{d.created_at?new Date(d.created_at).toLocaleString():"-"}</td></tr>))}</tbody></table>
        )}
      </div>
    </Page>
  );
}
