import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page } from "../components/ui";

export function Deployments() {
  const [items, setItems] = useState<any[]>([]);
  const [apps, setApps] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ application_id: "", environment: "test", image_tag: "", version: "" });

  async function load() {
    try { const [d,a] = await Promise.all([api.get<any[]>("/deployments"), api.get<any[]>("/applications")]); setItems(d); setApps(a); }
    catch(e:any){ setError(e.message); } finally { setLoading(false); }
  }
  useEffect(()=>{ load(); }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault();
    try { await api.post("/deployments", { ...form, application_id: form.application_id || null }); setForm({application_id:"",environment:"test",image_tag:"",version:""}); await load(); }
    catch(e:any){ setError(e.message); }
  }
  async function rollback(id:string){ try{ await api.post(`/deployments/${id}/rollback`, {}); await load(); } catch(e:any){ setError(e.message);} }

  return (
    <Page title="Deployments">
      {error && <ErrorMsg message={error} />}
      <form onSubmit={create} className="card grid grid-cols-1 md:grid-cols-5 gap-3 items-end">
        <div><label className="label">Application</label><select className="input" value={form.application_id} onChange={e=>setForm({...form,application_id:e.target.value})}><option value="">(none)</option>{apps.map(a=><option key={a.id} value={a.id}>{a.name}</option>)}</select></div>
        <div><label className="label">Environment</label><select className="input" value={form.environment} onChange={e=>setForm({...form,environment:e.target.value})}><option>dev</option><option>test</option><option>staging</option></select></div>
        <div><label className="label">Image Tag</label><input className="input" value={form.image_tag} onChange={e=>setForm({...form,image_tag:e.target.value})} placeholder="opspilot-sample-app:latest" /></div>
        <div><label className="label">Version</label><input className="input" value={form.version} onChange={e=>setForm({...form,version:e.target.value})} /></div>
        <button className="btn-primary">Record Deployment</button>
      </form>
      <div className="card">
        {loading ? "Loading..." : items.length===0 ? <Empty message="No deployment history yet." /> : (
          <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">ID</th><th>Env</th><th>Image</th><th>Status</th><th>Created</th><th></th></tr></thead>
          <tbody>{items.map(d=>(<tr key={d.id} className="border-t border-gray-800"><td className="py-2 font-mono text-xs">{d.id.slice(0,8)}</td><td>{d.environment}</td><td className="text-gray-400">{d.image_tag||"-"}</td><td><Badge status={d.status}/></td><td className="text-gray-400">{new Date(d.created_at).toLocaleString()}</td><td className="text-right"><button className="text-amber-400 text-xs" onClick={()=>rollback(d.id)}>Rollback</button></td></tr>))}</tbody></table>
        )}
      </div>
      <p className="text-xs text-gray-500">Rollback records a rollback deployment entry and marks the source as rolled_back. Runtime rollback is executed by the configured deployment target/workflow.</p>
    </Page>
  );
}
