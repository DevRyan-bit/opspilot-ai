import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page, StatCard } from "../components/ui";

export function Monitoring() {
  const [data, setData] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    Promise.all([api.get("/monitoring/summary"), api.get("/monitoring/health")]).then(([s,h])=>{setData(s); setHealth(h);}).catch(e=>setError(e.message));
  }, []);
  return (
    <Page title="Infrastructure Monitoring">
      {error && <ErrorMsg message={error} />}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard label="Applications" value={data?.totals?.applications ?? "-"} />
        <StatCard label="Deploy Success Rate" value={data?.totals?.deployment_success_rate_pct != null ? `${data.totals.deployment_success_rate_pct}%` : "N/A"} />
        <StatCard label="Active Incidents" value={data?.totals?.active_incidents ?? "-"} />
        <StatCard label="Monitoring Source" value={data?.source || "unknown"} hint={data?.infrastructure?.note} />
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card">
          <h2 className="font-semibold mb-2">Observability Stack</h2>
          <ul className="text-sm space-y-2 text-gray-300">
            <li>Prometheus: <span className="text-blue-400">http://localhost:9090</span> (scrapes backend, ai-engine, node-exporter, cAdvisor, sample-app)</li>
            <li>Grafana: <span className="text-blue-400">http://localhost:3000</span> (provisioned datasources for Prometheus/Loki)</li>
            <li>Loki/Promtail: centralized log aggregation configured for Docker/system logs</li>
            <li>Alertmanager: <span className="text-blue-400">http://localhost:9093</span> with basic alert rules</li>
          </ul>
          <p className="text-xs text-gray-500 mt-3">Live CPU/memory/container/HTTP metrics are collected by Prometheus when the stack is running. This page shows backend-recorded operational data and integration status; connect the Docker Compose monitoring services for full real-time dashboards.</p>
          {health && <div className="mt-3 text-xs text-gray-400">Provider config: {JSON.stringify(health.providers)}</div>}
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
