import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page, StatCard } from "../components/ui";

export function Security() {
  const [scans, setScans] = useState<any[]>([]);
  const [error, setError] = useState("");
  const [tool, setTool] = useState("trivy");

  async function load(){ try{ setScans(await api.get("/security/scans")); } catch(e:any){ setError(e.message);} }
  useEffect(()=>{ load(); }, []);

  async function queueScan(){ try{ await api.post("/security/scans", { tool, target: "workspace" }); await load(); } catch(e:any){ setError(e.message);} }

  const totals = scans.reduce((acc,s)=>({critical:acc.critical+s.critical_count, high:acc.high+s.high_count, medium:acc.medium+s.medium_count}), {critical:0,high:0,medium:0});
  return (
    <Page title="DevSecOps Security Center">
      {error && <ErrorMsg message={error} />}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard label="Scans Recorded" value={scans.length} />
        <StatCard label="Critical Findings" value={totals.critical} />
        <StatCard label="High Findings" value={totals.high} />
        <StatCard label="Medium Findings" value={totals.medium} />
      </div>
      <div className="card flex flex-wrap gap-3 items-end">
        <div><label className="label">Scan Tool</label><select className="input" value={tool} onChange={e=>setTool(e.target.value)}><option value="trivy">Trivy (container/filesystem)</option><option value="gitleaks">Gitleaks (secrets)</option><option value="bandit">Bandit (Python)</option><option value="dependency">Dependency Audit</option></select></div>
        <button className="btn-primary" onClick={queueScan}>Queue Scan Record</button>
        <p className="text-xs text-gray-400">Automated scans run in CI pipelines and can ingest results via <code>/api/v1/security/scans/ingest</code>. Local scan scripts: <code>scripts/security-scan.sh</code> (when tools installed).</p>
      </div>
      <div className="card">
        <h2 className="font-semibold mb-2">Scan History</h2>
        {scans.length===0 ? <Empty message="No security scans recorded yet." /> : (
          <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">Tool</th><th>Target</th><th>Status</th><th>C/H/M/L</th><th>Created</th></tr></thead>
          <tbody>{scans.map(s=>(<tr key={s.id} className="border-t border-gray-800 align-top"><td className="py-2 font-medium">{s.tool}</td><td className="text-gray-400">{s.target||"-"}</td><td><Badge status={s.status}/></td><td>{s.critical_count}/{s.high_count}/{s.medium_count}/{s.low_count}</td><td className="text-gray-400 text-xs">{new Date(s.created_at).toLocaleString()}</td></tr>))}</tbody></table>
        )}
      </div>
      <div className="card text-sm text-gray-300">
        <h2 className="font-semibold mb-2">Remediation Guidance</h2>
        <ul className="list-disc pl-5 space-y-1 text-gray-400">
          <li><b>Trivy:</b> Update base images and vulnerable packages; rebuild and rescan images.</li>
          <li><b>Gitleaks:</b> Rotate exposed secrets immediately, purge from history if needed, and enforce secret scanning pre-commit/CI.</li>
          <li><b>Bandit:</b> Fix insecure code patterns, validate inputs, and avoid unsafe deserialization/exec usage.</li>
          <li><b>Dependency audit:</b> Upgrade affected dependencies, pin secure versions, and verify compatibility with tests.</li>
        </ul>
      </div>
    </Page>
  );
}
