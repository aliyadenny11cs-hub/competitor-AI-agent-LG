# Competitor Finder

Full-stack app that finds competitors of a company using a LangGraph multi-agent workflow.

## Stack
- Frontend: React (Vite)
- Backend: FastAPI (Python)
- Workflow: LangGraph (3 agents: research, competitor discovery, analysis)
- Database: Neon (Postgres)

## Setup

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
# fill DATABASE_URL (Neon) and OPENAI_API_KEY
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Environment (backend/.env)
- DATABASE_URL: Neon Postgres connection string
- OPENAI_API_KEY: OpenAI (or compatible) API key
- LLM_BASE_URL: optional, default https://api.openai.com/v1
- LLM_MODEL: optional, default gpt-4o-mini
- FRONTEND_ORIGIN: optional CORS origin

## Neon setup
Create a project at https://console.neon.tech, copy the connection string into DATABASE_URL.