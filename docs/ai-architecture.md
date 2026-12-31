# AI Architecture

## Overview
OpsPilot Copilot provides advisory diagnostics for logs, deployment failures, incidents, and security findings. The design prioritizes local-first operation, privacy, and resilience.

## Components
- **Frontend Copilot UI** (`frontend/src/pages/Copilot.tsx`): collects question/log context and displays analysis, confidence, recommendations, and evidence.
- **Backend AI API** (`backend/app/api/v1/ai.py`): authenticated endpoints (`/api/v1/ai/analyze`, `/api/v1/ai/status`) that proxy to AI engine and apply deterministic fallback if engine is unavailable.
- **AI Engine** (`ai-engine/app/main.py`): provider abstraction behavior with:
  - **Ollama provider**: local inference via `OLLAMA_BASE_URL` (`/api/generate`) and configurable `OLLAMA_MODEL`.
  - **Deterministic rule-based fallback**: pattern-matching diagnostics for common failure modes (connectivity, OOM, auth/permission, image pull, crashes, disk, runtime errors, probe failures).

## Request Flow
1. User submits question/logs from Copilot or incident/security views.
2. Backend forwards context to AI engine with timeout and error handling.
3. AI engine attempts Ollama analysis when configured/healthy; on failure/unavailability returns deterministic fallback (if enabled).
4. Backend can also synthesize fallback response if AI engine unreachable.
5. UI renders advisory output with confidence/evidence; no automatic dangerous actions executed.

## Configuration
- `AI_PROVIDER=ollama`
- `OLLAMA_BASE_URL=http://host.docker.internal:11434`
- `OLLAMA_MODEL=qwen2.5:3b` (or another model from `ollama list`)
- `OLLAMA_TIMEOUT=60` seconds
- `AI_FALLBACK_ENABLED=true`
- `AI_ENGINE_URL` (backend -> ai-engine)

### Reaching Ollama from the containers
Ollama listens on 127.0.0.1 by default, which containers cannot reach. Choose one:

- **Ollama on this machine:** make it listen on Docker's bridge address. Avoid `0.0.0.0`: it exposes Ollama, which has no login, to your network.
  ```bash
  sudo systemctl edit ollama     # add:  [Service]
                                 #       Environment="OLLAMA_HOST=172.17.0.1"
  sudo systemctl restart ollama
  export OLLAMA_HOST=172.17.0.1  # so the ollama command still finds it
  ```
- **Ollama in Docker** (several GB): set `OLLAMA_BASE_URL=http://ollama:11434` in `.env`, then
  ```bash
  docker compose --profile ollama up -d
  docker compose exec ollama ollama pull qwen2.5:3b
  ```

`curl -s localhost:8100/health` shows whether the AI engine can reach it.

## Privacy & Safety
- Local inference preferred; no mandatory paid/external AI APIs.
- Prompts include only user-provided/contextual diagnostic data needed for analysis.
- Secrets must not be included in logs; users should redact sensitive values before submission.
- Outputs are **advisory only** and may be imperfect; confidence is provided.
- Sensitive operational actions (deploy/rollback/infra changes) require explicit user authorization and are not auto-executed by AI.

## Limitations
- Analysis quality depends on available logs/context and model capability.
- Without Ollama/model installed, responses use deterministic heuristics (reliable for common patterns, limited for novel issues).
- No guarantee of correctness; recommendations should be validated against system state and change controls.
