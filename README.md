# 🏥 HealthAI Assistant — Live Production Project

> **A complete, executable AI system for healthcare** combining RAG, Agents, MCP, Memory, Guardrails, Observability, and Cost Optimization — all with free APIs and zero-cost infrastructure.

## Architecture Overview

```
User → FastAPI → Input Guard → Agent Supervisor → Specialized Workers
                                                    ├── Medical RAG (FAISS + local embeddings)
                                                    ├── Drug Agent (OpenFDA API)
                                                    ├── Symptom Checker (LLM + guidelines)
                                                    └── Patient DB (SQLite)
                                                    ↓
                                              Output Guard → Memory Store → Response
```

## What This Project Demonstrates

| Module | Implementation |
|--------|---------------|
| **M0** — Foundations | Docker, `.env`, structured project layout |
| **M1** — Python for AI | Pydantic v2, async/await, Loguru |
| **M2** — Backend | FastAPI, SSE streaming, dependency injection |
| **M3** — LLM | Groq free API (Mixtral 8x7B), token management |
| **M4** — Prompt Engineering | System prompts, few-shot, structured outputs |
| **M5** — Embeddings | sentence-transformers (local, free) |
| **M6** — RAG | Medical document chunking, FAISS vector search |
| **M7** — Agents | ReAct pattern, Supervisor + Worker agents |
| **M8** — Tool Calling | JSON schema tools, argument validation |
| **M9** — MCP | Custom MCP server for medical data |
| **M10** — Memory | Patient context memory with SQLite |
| **M11** — Evaluation | Golden dataset, LLM-as-judge |
| **M12** — Observability | OpenTelemetry traces, structured logs |
| **M13** — Security | Input guardrails, PII scrubbing, medical disclaimers |
| **M14** — Multimodal | (Extensible — image analysis for medical charts) |
| **M15** — System Design | Caching, circuit breakers, queue architecture |
| **M16** — AWS | (Docker-ready for ECS deployment) |
| **M17** — Kubernetes | (K8s manifests included) |
| **M18** — Production | CI/CD pipeline, load testing, rollback |
| **M19** — Product | Streaming chat, citations, feedback collection |
| **M20** — Cost | Model routing, semantic caching |
| **M21** — Enterprise | Multi-tenant, audit logs, prompt registry |
| **M22** — Trends | Hybrid SLM/Cloud routing |
| **M23** — Sentinel | Full capstone integration |

## Quick Start (5 minutes)

### Prerequisites
- Python 3.10+
- pip

### Setup

```bash
# 1. Navigate to project
cd Live-HealthAI-Assistant

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment
cp .env.example .env
# Edit .env — get a free Groq API key from https://console.groq.com

# 5. Seed medical knowledge base
python scripts/seed_data.py

# 6. Run the application
uvicorn app.main:app --reload --port 8000

# 7. Open in browser
open http://localhost:8000
```

### Test It

```bash
# Chat with the HealthAI Assistant
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I have a headache and fever for 3 days",
    "user_id": "patient_001",
    "session_id": "session_001"
  }'

# Look up a drug
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Tell me about Aspirin and its side effects",
    "user_id": "patient_001",
    "session_id": "session_001"
  }'

# Check health
curl http://localhost:8000/health
```

## Free APIs Used

| Service | Purpose | Cost | Key Needed? |
|---------|---------|------|-------------|
| **Groq** | LLM inference (Mixtral 8x7B) | Free (30 req/min) | Yes (free signup) |
| **OpenFDA** | Drug information database | Free | No |
| **SQLite** | Patient records, memory | Free (built-in) | No |
| **FAISS** | Vector search | Free (local) | No |
| **sentence-transformers** | Embeddings | Free (local) | No |

## Project Structure

```
Live-HealthAI-Assistant/
├── README.md
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── Makefile
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── config.py                  # Configuration
│   ├── database.py                # SQLite setup
│   ├── models.py                  # Pydantic models
│   ├── api/
│   │   ├── routes.py              # API endpoints
│   │   └── streaming.py           # SSE streaming
│   ├── rag/
│   │   ├── medical_rag.py         # Medical RAG pipeline
│   │   ├── chunker.py             # Document chunking
│   │   ├── embedder.py            # Free local embeddings
│   │   └── vector_store.py        # FAISS vector store
│   ├── agents/
│   │   ├── supervisor.py          # Agent supervisor
│   │   ├── medical_agent.py       # Medical diagnosis agent
│   │   ├── drug_agent.py          # Drug information agent
│   │   └── appointment_agent.py   # Scheduling agent
│   ├── tools/
│   │   ├── drug_lookup.py         # OpenFDA drug API
│   │   ├── symptom_checker.py     # Symptom analysis
│   │   └── patient_db.py          # Patient database tools
│   ├── mcp/
│   │   ├── medical_mcp_server.py  # MCP server
│   │   └── handlers.py            # MCP handlers
│   ├── memory/
│   │   ├── patient_memory.py      # Patient context
│   │   └── session_store.py       # Session management
│   ├── guardrails/
│   │   ├── input_guard.py         # Input validation
│   │   ├── pii_scrubber.py        # PII detection
│   │   └── medical_safety.py      # Medical disclaimers
│   ├── observability/
│   │   ├── logger.py              # Structured logging
│   │   ├── tracer.py              # Request tracing
│   │   └── metrics.py             # Cost tracking
│   └── seed_data/
│       ├── medical_knowledge.py   # Seed medical documents
│       └── seed_patients.py       # Sample patient data
├── tests/
│   ├── test_rag.py
│   ├── test_agents.py
│   └── test_api.py
├── kubernetes/
│   ├── deployment.yaml
│   └── service.yaml
└── scripts/
    ├── setup.sh
    └── seed_data.py
```

## Medical Disclaimer

> **⚠️ IMPORTANT:** This is a demonstration project for educational purposes. It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of qualified health providers with any questions regarding medical conditions.