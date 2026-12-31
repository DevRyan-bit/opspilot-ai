import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page } from "../components/ui";

export function Incidents() {
  const [items, setItems] = useState<any[]>([]);
  const [apps, setApps] = useState<any[]>([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ title: "", description: "", severity: "medium", application_id: "" });
  const [selected, setSelected] = useState<any>(null);

  async function load(){ try{ const [i,a]=await Promise.all([api.get<any[]>("/incidents"), api.get<any[]>("/applications")]); setItems(i); setApps(a); setSelected((s:any)=>s && (i.find(x=>x.id===s.id) || s));} catch(e:any){ setError(e.message);} }
  useEffect(()=>{ load(); const timer = setInterval(load, 15000); return () => clearInterval(timer); }, []);

  async function create(e: React.FormEvent){ e.preventDefault(); try{ await api.post("/incidents", {...form, application_id: form.application_id||null}); setForm({title:"",description:"",severity:"medium",application_id:""}); await load(); } catch(e:any){ setError(e.message);} }
  async function simulate(){ try{ await api.post("/incidents/simulate", {}); await load(); } catch(e:any){ setError(e.message);} }
  async function setStatus(id:string,status:string){ try{ await api.patch(`/incidents/${id}`, {status}); await load(); } catch(e:any){ setError(e.message);} }
  async function analyze(inc:any){
    try {
      const res = await api.post<any>("/ai/analyze", { kind:"incident", logs: inc.logs || inc.description || inc.title, incident_id: inc.id });
      await api.patch(`/incidents/${inc.id}`, { ai_summary: `[${res.engine}] confidence=${res.confidence}\n${res.likely_cause || res.summary}\nRecommendations: ${(res.recommendations||[]).join("; ")}` });
      await load();
    } catch(e:any){ setError(e.message); }
  }

  return (
    <Page title="Incident Management" actions={<div className="flex gap-2"><button className="btn-secondary" onClick={simulate}>Simulate Failure</button></div>}>
      {error && <ErrorMsg message={error} />}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <form onSubmit={create} className="card space-y-3">
          <h2 className="font-semibold">Create Incident</h2>
          <div><label className="label">Title</label><input className="input" value={form.title} onChange={e=>setForm({...form,title:e.target.value})} required /></div>
          <div><label className="label">Severity</label><select className="input" value={form.severity} onChange={e=>setForm({...form,severity:e.target.value})}><option>critical</option><option>high</option><option>medium</option><option>low</option></select></div>
          <div><label className="label">Application</label><select className="input" value={form.application_id} onChange={e=>setForm({...form,application_id:e.target.value})}><option value="">(none)</option>{apps.map(a=><option key={a.id} value={a.id}>{a.name}</option>)}</select></div>
          <div><label className="label">Description</label><textarea className="input" rows={4} value={form.description} onChange={e=>setForm({...form,description:e.target.value})} /></div>
          <button className="btn-primary">Create</button>
        </form>
        <div className="card lg:col-span-2">
          <h2 className="font-semibold mb-2">Incidents</h2>
          {items.length===0 ? <Empty message="No incidents recorded." /> : (
            <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">Title</th><th>Severity</th><th>Status</th><th>Detected</th><th></th></tr></thead>
            <tbody>{items.map(i=>(<tr key={i.id} className="border-t border-gray-800"><td className="py-2"><button className="text-left hover:underline" onClick={()=>setSelected(i)}>{i.title}</button></td><td><Badge status={i.severity}/></td><td><Badge status={i.status}/></td><td className="text-gray-400 text-xs">{new Date(i.detected_at||i.created_at).toLocaleString()}</td><td className="text-right space-x-2 text-xs"><button className="text-amber-400" onClick={()=>setStatus(i.id,"acknowledged")}>Ack</button><button className="text-green-400" onClick={()=>setStatus(i.id,"resolved")}>Resolve</button><button className="text-blue-400" onClick={()=>analyze(i)}>AI Analyze</button></td></tr>))}</tbody></table>
          )}
        </div>
      </div>
      {selected && (
        <div className="card">
          <div className="flex justify-between"><h2 className="font-semibold">Incident Details</h2><button className="text-gray-400" onClick={()=>setSelected(null)}>Close</button></div>
          <div className="grid grid-cols-2 gap-2 text-sm mt-2"><div><span className="text-gray-400">ID:</span> <span className="font-mono text-xs">{selected.id}</span></div><div><span className="text-gray-400">Source:</span> {selected.source}</div></div>
          <p className="text-sm mt-2 whitespace-pre-wrap">{selected.description || "No description."}</p>
          {selected.logs && <pre className="mt-2 p-3 bg-black/40 rounded text-xs overflow-auto max-h-48">{selected.logs}</pre>}
          {selected.ai_summary && <div className="mt-2 p-3 border border-blue-900/40 rounded"><div className="text-sm font-medium mb-1">AI Summary (advisory)</div><pre className="text-xs whitespace-pre-wrap text-gray-300">{selected.ai_summary}</pre></div>}
        </div>
      )}
    </Page>
  );
}
