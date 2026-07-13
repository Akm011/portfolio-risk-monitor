# Portfolio Risk & Compliance Monitor

AI-powered multi-agent system for portfolio risk analysis, news sentiment scoring, compliance checks, and structured report generation — built for the IITM Capstone project.

## Architecture

```text
React Dashboard  →  FastAPI Gateway  →  LangGraph Orchestrator
                                           ├── Data Ingestion Agent
                                           ├── Risk Analysis Agent
                                           ├── News Sentiment Agent
                                           ├── Compliance Agent (human-in-the-loop)
                                           └── Report Generation Agent
```

## Folder Structure

```text
portfolio-risk-monitor/
├── backend/
│   ├── agents/              # Five specialized agents
│   ├── orchestrator/        # LangGraph StateGraph
│   ├── api/                 # FastAPI endpoints
│   ├── schemas/             # Pydantic models + AgentState
│   ├── observability/       # AgentOps + Azure App Insights hooks
│   ├── services/            # Session store (memory / Redis)
│   ├── data/                # Mock interfaces for parallel dev
│   └── tests/
├── frontend/
│   └── src/components/      # Dashboard, charts, trace viewer
├── docker-compose.yml
└── .github/workflows/
```

## Quick Start (Local)

### 1. Backend

```bash
cd portfolio-risk-monitor
python -m venv .venv
.venv\Scripts\activate
pip install -r backend/requirements.txt
copy .env.example .env
uvicorn backend.api.main:app --reload
```

API docs: http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: http://localhost:5173

### 3. Run Tests

```bash
pytest
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/api/v1/portfolio/sample` | Sample Indian equity portfolio |
| POST | `/api/v1/analyze` | Run full agent pipeline |
| POST | `/api/v1/approve` | Resume after compliance interrupt |
| GET | `/api/v1/report/{session_id}` | Fetch stored analysis result |

## Team Module Ownership (from planning)

| Area | Suggested Owner |
|------|-----------------|
| Data Ingestion Agent | Krishna |
| Risk Analysis Agent | JB |
| Compliance Agent | Ashutosh |
| News Sentiment / RAG | Kalap |
| Report + Frontend | GP / JB |
| LangGraph + FastAPI orchestration | Ashutosh |
| AgentOps + vector store | Krishna |
| Human-in-the-loop flow | Eswar |

## MVP Notes

- Enable **mock data** in the UI to develop without API keys.
- Add Azure OpenAI, Alpha Vantage, NewsAPI, and AgentOps keys in `.env` for full integration.
- Redis is optional (`USE_REDIS=false` by default); turn on for shared session state.

## Docker

```bash
docker compose up --build
```

## Next Steps

1. Wire Azure OpenAI into report generation prompts.
2. Replace keyword sentiment with FAISS RAG + embeddings.
3. Add GitHub Actions deploy to Azure Container Apps.
4. Expand compliance rules (SEBI/RBI references).
