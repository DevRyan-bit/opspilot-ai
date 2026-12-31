import { ConnectedAccounts } from "../components/SocialLogin";
import { Page } from "../components/ui";

export function SettingsPage() {
  return (
    <Page title="Settings">
      <ConnectedAccounts />
      <div className="card space-y-3 text-sm text-gray-300">
        <h2 className="font-semibold text-white">Environment Configuration</h2>
        <p>Configuration is managed via environment variables. Copy <code>.env.example</code> to <code>.env</code> and adjust values for your environment. Never commit real credentials.</p>
        <ul className="list-disc pl-5 text-gray-400 space-y-1">
          <li><b>Backend:</b> <code>DATABASE_URL</code>, <code>SECRET_KEY</code>, JWT and CORS settings</li>
          <li><b>AI:</b> <code>OLLAMA_BASE_URL</code>, <code>OLLAMA_MODEL</code>, <code>AI_FALLBACK_ENABLED</code></li>
          <li><b>Monitoring:</b> Prometheus/Grafana/Loki/Alertmanager URLs</li>
          <li><b>Frontend:</b> <code>VITE_API_BASE_URL</code></li>
        </ul>
      </div>
      <div className="card space-y-2 text-sm">
        <h2 className="font-semibold">Service Endpoints (local)</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-gray-400">
          <div>Frontend: http://localhost:5173</div>
          <div>Backend API: http://localhost:8000/docs</div>
          <div>AI Engine: http://localhost:8100/health</div>
          <div>Prometheus: http://localhost:9090</div>
          <div>Grafana: http://localhost:3000</div>
          <div>Alertmanager: http://localhost:9093</div>
        </div>
      </div>
    </Page>
  );
}
