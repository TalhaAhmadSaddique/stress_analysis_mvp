# Stress Analysis (TRL4 prototype)

Minimal full-stack app: user text → AI (Claude or Ollama) → structured JSON → UI.

## App UI

![Stress Analysis web app — input, quick-fill prompts, and results](docs/assets/app-ui.png)

## Prerequisites

- Python 3.11+
- Node.js 20+ (for the frontend)
- Anthropic API key **or** [Ollama](https://ollama.com/) running locally

## Configuration

Copy `.env.example` to `backend/.env` and set variables:

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Required when `USE_OLLAMA=false` |
| `USE_OLLAMA` | `true` to use Ollama instead of Claude |
| `OLLAMA_MODEL` | Ollama model name (e.g. `llama3`) |
| `OLLAMA_BASE_URL` | Ollama API base URL (default `http://localhost:11434`) |

Optional for the frontend: `frontend/.env` with `VITE_API_URL=http://localhost:8000` if you are not using the Vite dev proxy.

## Backend setup

```bash
cd backend
python -m venv .venv
```

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env` from `.env.example`, then run:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Health check: [http://localhost:8000/health](http://localhost:8000/health)

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open the URL shown (typically [http://localhost:5173](http://localhost:5173)). The Vite config proxies `/analyze` and `/health` to `http://127.0.0.1:8000`, so keep the backend running on port 8000.

## Using Ollama

1. Install [Ollama](https://ollama.com/) and pull a model, e.g. `ollama pull llama3`.
2. Ensure the server is listening (default `http://localhost:11434`).
3. Set `USE_OLLAMA=true` and `OLLAMA_MODEL` to match your pulled model in `backend/.env`.

## Run the full system

1. Terminal A — backend: `cd backend`, activate venv, `uvicorn main:app --reload --port 8000`
2. Terminal B — frontend: `cd frontend`, `npm run dev`
3. Use the app in the browser; use quick-fill buttons or type your own text and submit.

If the AI call fails or the model returns invalid JSON, the API responds with HTTP 500 and the UI shows: **AI analysis failed. Please try again.**

## Project layout

- `backend/main.py` — FastAPI app and `/analyze`
- `backend/services/ai_service.py` — Claude vs Ollama
- `backend/services/validation.py` — JSON schema validation
- `frontend/` — React (Vite) UI

No database and no authentication.
