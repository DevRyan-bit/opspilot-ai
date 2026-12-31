import { useState } from "react";
import { api } from "../api";
import { ErrorMsg, Page } from "../components/ui";

type Msg = { role: "user"|"assistant"; content: string };

export function Copilot() {
  const [input, setInput] = useState("");
  const [logs, setLogs] = useState("");
  const [messages, setMessages] = useState<Msg[]>([
    { role: "assistant", content: "I’m OpsPilot Copilot. I can analyze logs, deployment failures, incidents, and security findings. Recommendations are advisory—sensitive actions require explicit authorization. I work with local Ollama when available and fall back to deterministic diagnostics." }
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function send() {
    if (!input.trim() && !logs.trim()) return;
    const q = input.trim();
    const userMsg = q + (logs.trim() ? "\n\n[logs provided]" : "");
    setMessages(m=>[...m, {role:"user", content: userMsg}]);
    setInput(""); setLoading(true); setError("");
    try {
      const res = await api.post<any>("/ai/analyze", { kind: "chat", question: q, logs, context: { source: "copilot-ui" } });
      const text = `Engine: ${res.engine || "fallback"}${res.model ? ` (${res.model})` : ""}\nConfidence: ${res.confidence ?? "n/a"}\n\nLikely cause: ${res.likely_cause || res.summary || "n/a"}\n\nRecommendations:\n- ${(res.recommendations||["None"]).join("\n- ")}\n\nEvidence:\n${(res.evidence||[]).slice(0,5).map((e:string)=>`- ${e}`).join("\n") || "- (none provided)"}\n\nAdvisory only: ${res.advisory_only !== false}`;
      setMessages(m=>[...m, {role:"assistant", content: text}]);
    } catch(e:any){ setError(e.message); }
    finally { setLoading(false); }
  }

  return (
    <Page title="OpsPilot Copilot">
      {error && <ErrorMsg message={error} />}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="card lg:col-span-2 flex flex-col h-[70vh]">
          <div className="flex-1 overflow-auto space-y-3 pr-2">
            {messages.map((m,i)=>(
              <div key={i} className={`p-3 rounded-lg text-sm whitespace-pre-wrap ${m.role==="user"?"bg-blue-950/40 border border-blue-900/40 ml-8":"bg-bg-muted mr-8"}`}>{m.content}</div>
            ))}
            {loading && <div className="text-sm text-gray-400">Analyzing...</div>}
          </div>
          <div className="mt-3 space-y-2">
            <textarea className="input" rows={3} placeholder="Ask: Why did my deployment fail?" value={input} onChange={e=>setInput(e.target.value)} />
            <div className="flex justify-end"><button className="btn-primary" onClick={send} disabled={loading}>Send</button></div>
          </div>
        </div>
        <div className="card space-y-3">
          <h2 className="font-semibold">Context / Logs</h2>
          <p className="text-xs text-gray-400">Paste relevant logs or error output for more accurate diagnosis. AI uses local Ollama if available; otherwise deterministic rules apply.</p>
          <textarea className="input h-[50vh]" placeholder="Paste pipeline/build/container logs here..." value={logs} onChange={e=>setLogs(e.target.value)} />
        </div>
      </div>
    </Page>
  );
}
