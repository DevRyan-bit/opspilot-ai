import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page } from "../components/ui";

export function Applications() {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ name: "", description: "", repo_url: "" });
  const [saving, setSaving] = useState(false);
  const [toast, setToast] = useState("");

  async function load() { try { setItems(await api.get("/applications")); } catch(e:any){ setError(e.message); } finally { setLoading(false); } }
  useEffect(()=>{ load(); }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault(); setSaving(true); setError("");
    try { await api.post("/applications", form); setForm({name:"",description:"",repo_url:""}); setToast("Application created"); await load(); }
    catch(e:any){ setError(e.message); } finally { setSaving(false); setTimeout(()=>setToast(""),3000); }
  }
  async function remove(id:string){ if(!confirm("Delete application?")) return; try{ await api.del(`/applications/${id}`); await load(); } catch(e:any){ setError(e.message);} }

  return (
    <Page title="Applications">
      {toast && <div className="card border-green-900/50 text-green-300 text-sm">{toast}</div>}
      {error && <ErrorMsg message={error} />}
      <form onSubmit={create} className="card grid grid-cols-1 md:grid-cols-4 gap-3 items-end">
        <div><label className="label">Name</label><input className="input" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} required /></div>
        <div><label className="label">Repository URL</label><input className="input" value={form.repo_url} onChange={e=>setForm({...form,repo_url:e.target.value})} placeholder="https://..." /></div>
        <div><label className="label">Description</label><input className="input" value={form.description} onChange={e=>setForm({...form,description:e.target.value})} /></div>
        <button className="btn-primary" disabled={saving}>{saving?"Saving...":"Add Application"}</button>
      </form>
      <div className="card">
        {loading ? "Loading..." : items.length===0 ? <Empty message="No applications registered yet." /> : (
          <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">Name</th><th className="text-left">Status</th><th className="text-left">Repository</th><th className="text-left">Created</th><th></th></tr></thead>
          <tbody>{items.map(a=>(<tr key={a.id} className="border-t border-gray-800"><td className="py-2 font-medium">{a.name}</td><td><Badge status={a.status}/></td><td className="text-gray-400 truncate max-w-xs">{a.repo_url||"-"}</td><td className="text-gray-400">{new Date(a.created_at).toLocaleString()}</td><td className="text-right"><button className="text-red-400 text-xs" onClick={()=>remove(a.id)}>Delete</button></td></tr>))}</tbody></table>
        )}
      </div>
    </Page>
  );
}
