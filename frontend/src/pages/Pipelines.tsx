import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page } from "../components/ui";

export function Pipelines() {
  const [pipelines, setPipelines] = useState<any[]>([]);
  const [runs, setRuns] = useState<any[]>([]);
  const [apps, setApps] = useState<any[]>([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ name: "", provider: "github", application_id: "" });

  async function load() {
    try {
      const [p,r,a] = await Promise.all([api.get<any[]>("/pipelines"), api.get<any[]>("/pipelines/runs"), api.get<any[]>("/applications")]);
      setPipelines(p); setRuns(r); setApps(a);
    } catch(e:any){ setError(e.message); }
  }
  useEffect(()=>{ load(); }, []);

  async function createPipeline(e: React.FormEvent){ e.preventDefault(); try{ await api.post("/pipelines", {...form, application_id: form.application_id||null}); setForm({name:"",provider:"github",application_id:""}); await load(); } catch(e:any){ setError(e.message);} }
  async function trigger(pipelineId?: string){ try{ await api.post("/pipelines/runs", { pipeline_id: pipelineId||null, trigger:"manual", branch:"main" }); await load(); } catch(e:any){ setError(e.message);} }

  return (
    <Page title="CI/CD Pipelines">
      {error && <ErrorMsg message={error} />}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <form onSubmit={createPipeline} className="card space-y-3">
          <h2 className="font-semibold">Register Pipeline</h2>
          <div><label className="label">Name</label><input className="input" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} required /></div>
          <div><label className="label">Provider</label><select className="input" value={form.provider} onChange={e=>setForm({...form,provider:e.target.value})}><option value="github">GitHub Actions</option><option value="gitlab">GitLab CI</option></select></div>
          <div><label className="label">Application</label><select className="input" value={form.application_id} onChange={e=>setForm({...form,application_id:e.target.value})}><option value="">(none)</option>{apps.map(a=><option key={a.id} value={a.id}>{a.name}</option>)}</select></div>
          <button className="btn-primary">Create Pipeline</button>
        </form>
        <div className="card">
          <h2 className="font-semibold mb-2">Configured Pipelines</h2>
          {pipelines.length===0 ? <Empty message="No pipelines configured." /> : <ul className="space-y-2">{pipelines.map(p=>(<li key={p.id} className="flex items-center justify-between border-b border-gray-800 pb-2"><div><div className="font-medium">{p.name}</div><div className="text-xs text-gray-400">{p.provider}</div></div><button className="btn-secondary text-xs" onClick={()=>trigger(p.id)}>Trigger Run</button></li>))}</ul>}
        </div>
      </div>
      <div className="card">
        <div className="flex justify-between items-center mb-2"><h2 className="font-semibold">Pipeline Runs</h2><button className="btn-secondary text-xs" onClick={()=>trigger()}>Manual Run</button></div>
        {runs.length===0 ? <Empty message="No pipeline runs recorded." /> : (
          <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">Run</th><th>Status</th><th>Trigger</th><th>Branch</th><th>Commit</th><th>Created</th></tr></thead>
          <tbody>{runs.map(r=>(<tr key={r.id} className="border-t border-gray-800"><td className="py-2 font-mono text-xs">{r.id.slice(0,8)}</td><td><Badge status={r.status}/></td><td>{r.trigger}</td><td>{r.branch||"-"}</td><td className="font-mono text-xs">{r.commit_sha?.slice(0,7)||"-"}</td><td className="text-gray-400">{new Date(r.created_at).toLocaleString()}</td></tr>))}</tbody></table>
        )}
      </div>
      <div className="card text-sm text-gray-400">
        <h2 className="font-semibold text-white mb-1">CI/CD Configurations</h2>
        <p>Executable workflow definitions are provided in <code>.github/workflows/ci.yml</code>, <code>.github/workflows/cd.yml</code>, and <code>.gitlab-ci.yml</code> for linting, tests, security scans, image builds, and deployment stages. Pipeline run records here reflect tracked executions from the platform/API and demo workflows.</p>
      </div>
    </Page>
  );
}
