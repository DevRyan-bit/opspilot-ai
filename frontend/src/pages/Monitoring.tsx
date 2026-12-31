import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page, StatCard } from "../components/ui";

export function Monitoring() {
  const [data, setData] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    const load = () => Promise.all([api.get("/monitoring/summary"), api.get("/monitoring/health")]).then(([s,h])=>{setData(s); setHealth(h); setError("");}).catch(e=>setError(e.message));
    load();
    const timer = setInterval(load, 15000);
    return () => clearInterval(timer);
  }, []);
  const infra = data?.infrastructure;
  return (
    <Page title="Infrastructure Monitoring">
      {error && <ErrorMsg message={error} />}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard label="Applications" value={data?.totals?.applications ?? "-"} />
        <StatCard label="Deploy Success Rate" value={data?.totals?.deployment_success_rate_pct != null ? `${data.totals.deployment_success_rate_pct}%` : "N/A"} />
        <StatCard label="Active Incidents" value={data?.totals?.active_incidents ?? "-"} />
        <StatCard label="Infrastructure" value={<Badge status={infra?.status || "unknown"} />} hint={infra?.message} />
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card">
          <h2 className="font-semibold mb-2">Service Health</h2>
          {!infra?.services?.length ? <Empty message={infra?.message || "Loading..."} /> : (
            <ul className="text-sm space-y-2 text-gray-300">{infra.services.map((s:any)=>(<li key={s.name} className="flex justify-between border-b border-gray-800 pb-1"><span>{s.name}</span><Badge status={s.up ? "up" : "down"}/></li>))}</ul>
          )}
          {health && <div className="mt-3 flex flex-wrap gap-3 text-xs text-gray-400">{Object.entries<string>(health.providers).map(([name,status])=>(<span key={name}>{name} <Badge status={status}/></span>))}</div>}
          <p className="text-xs text-gray-500 mt-3">Live from Prometheus, refreshed every 15 seconds. Dashboards: <a className="text-blue-400" href="http://localhost:3000">Grafana</a></p>
        </div>
        <div className="card">
          <h2 className="font-semibold mb-2">Recent Pipeline Runs</h2>
          {!data?.recent_pipeline_runs?.length ? <Empty message="No pipeline runs." /> : <ul className="space-y-2 text-sm">{data.recent_pipeline_runs.map((r:any)=>(<li key={r.id} className="flex justify-between border-b border-gray-800 pb-1"><span className="font-mono text-xs">{r.id.slice(0,8)} {r.branch||""}</span><Badge status={r.status}/></li>))}</ul>}
        </div>
      </div>
      <div className="card">
        <h2 className="font-semibold mb-2">Recent Deployments</h2>
        {!data?.recent_deployments?.length ? <Empty message="No deployments." /> : <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">ID</th><th>Env</th><th>Image</th><th>Status</th></tr></thead><tbody>{data.recent_deployments.map((d:any)=>(<tr key={d.id} className="border-t border-gray-800"><td className="py-2 font-mono text-xs">{d.id.slice(0,8)}</td><td>{d.environment}</td><td>{d.image_tag||"-"}</td><td><Badge status={d.status}/></td></tr>))}</tbody></table>}
      </div>
    </Page>
  );
}
