# SentinelAI
### Agentic Cyber Resilience Platform for Critical National Infrastructure

SentinelAI is a full-stack, multi-agent cybersecurity platform purpose-built for
critical infrastructure (energy, water, manufacturing OT/ICS environments). It
combines classical ML anomaly detection, a LangGraph agentic pipeline, a RAG
threat-intelligence knowledge base, a graph-based Cyber Digital Twin, and an
executive-facing React dashboard.

## Core Components

1. **Behavioral Anomaly Detection Agent** — Isolation Forest + a dependency-free NumPy Autoencoder fused into a single anomaly score per network event.
2. **Threat Attribution Agent** — Rule-based actor/TTP profiling using MITRE technique overlap and port/protocol signatures.
3. **Vulnerability Prioritization Agent** — Ranks open CVEs per asset using CVSS + EPSS + exploit availability + asset criticality.
4. **Autonomous Incident Response Agent** — Decides monitor / escalate / auto-respond, and can execute Block IP, Isolate Endpoint, Generate Report.
5. **Cyber Digital Twin** — OT/IT network graph (Purdue-model layout) simulating lateral movement, attack paths, and blast radius. Available via fast in-memory NetworkX **and** a persistent **Neo4j** graph database (Cypher queries) for graph/NoSQL demonstration.
6. **RAG Threat Intelligence Agent** — ChromaDB vector store (local sentence-transformer embeddings, no API key needed) grounding analyst Q&A in a curated ICS threat-intel corpus.
7. **MITRE ATT&CK Mapper** — Keyword + heuristic mapping of events/threats to ATT&CK for ICS techniques, aggregated into a heatmap.
8. **Risk Scoring Engine** — Fuses anomaly, attribution confidence, vulnerability exposure, and asset criticality into 0-100 risk scores at the event, threat, asset, and organization level.
9. **Executive Dashboard** — React + Tailwind + Recharts UI: KPI cards (Active Threats, Risk Score, MTTD, MTTR), Threat Timeline, MITRE Heatmap, Attack Graph, Risk Trend, live Incident Response actions, and RAG search.

## Folder Structure

```
SentinelAI/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entrypoint
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py                 # SQLAlchemy ORM (SQLite)
│   │   ├── schemas.py                # Pydantic schemas
│   │   ├── routers/                  # All FastAPI endpoints
│   │   │   ├── anomaly.py
│   │   │   ├── threats.py
│   │   │   ├── vulnerability.py
│   │   │   ├── incident_response.py
│   │   │   ├── digital_twin.py
│   │   │   ├── threat_intel.py
│   │   │   ├── mitre.py
│   │   │   ├── risk.py
│   │   │   └── dashboard.py
│   │   ├── agents/                   # LangGraph pipeline
│   │   │   ├── state.py
│   │   │   ├── graph.py
│   │   │   ├── anomaly_agent.py
│   │   │   ├── attribution_agent.py
│   │   │   ├── vuln_agent.py
│   │   │   ├── rag_agent.py
│   │   │   ├── response_agent.py
│   │   │   └── prompts.py
│   │   ├── ml/
│   │   │   ├── isolation_forest.py
│   │   │   ├── autoencoder.py
│   │   │   └── risk_scoring.py
│   │   ├── mitre/
│   │   │   ├── attack_data.json
│   │   │   └── mapper.py
│   │   ├── digital_twin/
│   │   │   ├── network_graph.py
│   │   │   └── simulator.py
│   │   ├── graphdb/                  # Neo4j (NoSQL/graph DB) layer
│   │   │   ├── neo4j_client.py
│   │   │   ├── sync.py
│   │   │   └── queries.py
│   │   ├── rag/
│   │   │   ├── vector_store.py       # ChromaDB
│   │   │   └── ingest.py
│   │   ├── incident_response/
│   │   │   └── actions.py
│   │   ├── utils/
│   │   │   └── logger.py
│   │   └── data/                     # sample datasets
│   │       ├── sample_assets.json
│   │       ├── sample_network_logs.json
│   │       ├── sample_vulnerabilities.json
│   │       └── sample_threat_intel.json
│   ├── seed_data.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── index.css
│   │   ├── api.js
│   │   ├── components/
│   │   │   ├── DashboardCards.jsx
│   │   │   ├── ThreatTimeline.jsx
│   │   │   ├── MitreHeatmap.jsx
│   │   │   ├── AttackGraph.jsx
│   │   │   ├── RiskTrend.jsx
│   │   │   ├── IncidentPanel.jsx
│   │   │   └── ThreatIntelPanel.jsx
│   │   └── pages/
│   │       └── ExecutiveDashboard.jsx
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── Dockerfile
└── docker-compose.yml
```

## Tech Stack

- **Frontend:** React 18, Tailwind CSS, Recharts, Axios, lucide-react
- **Backend:** FastAPI, Python 3.11
- **AI/Agents:** LangGraph, LangChain, ChromaDB (local sentence-transformer embeddings)
- **ML:** scikit-learn Isolation Forest, NumPy Autoencoder, NetworkX graph analysis
- **Databases:** SQLite (relational: events/threats/vulns/actions), ChromaDB (vector store), **Neo4j** (graph store for the Digital Twin — great for a NoSQL/graph-DB assignment)
- **Infra:** Docker, Docker Compose

---

## Option A — Run Everything With Docker (recommended)

Requires Docker + Docker Compose installed.

```bash
# from the SentinelAI/ project root
docker compose up --build
```

This starts three containers:
- `neo4j` — Neo4j 5 Community, browser UI at http://localhost:7474 (user: `neo4j`, pass: `sentinelai123`)
- `backend` — FastAPI at http://localhost:8000 (docs at http://localhost:8000/docs)
- `frontend` — React dashboard at http://localhost:5173

Once containers are up, seed the sample data (run once):

```bash
docker exec -it sentinelai-backend python seed_data.py
docker exec -it sentinelai-backend curl -X POST http://localhost:8000/anomaly/train
docker exec -it sentinelai-backend curl -X POST http://localhost:8000/digital-twin/neo4j/sync
```

Then open **http://localhost:5173** for the dashboard.

To generate some active threats to see the dashboard populated, replay a few
anomalous events from the sample log through the full agentic pipeline:

```bash
curl -X POST http://localhost:8000/threats/investigate \
  -H "Content-Type: application/json" \
  -d '{"src_ip":"185.220.101.7","dst_ip":"10.10.1.11","src_port":51122,"dst_port":502,"protocol":"MODBUS","bytes_sent":1200,"bytes_received":80,"duration":0.4,"packet_count":9500,"asset_id":"PLC-101"}'
```

---

## Option B — Run Locally Without Docker

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# optional: start Neo4j locally via Docker only (still using local Python for backend)
docker run -d --name sentinelai-neo4j -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/sentinelai123 neo4j:5.23-community

cp .env.example .env

python seed_data.py                 # seeds SQLite + ChromaDB
uvicorn app.main:app --reload --port 8000
```

Backend now running at http://localhost:8000 (Swagger docs: `/docs`).

In a second terminal, train the anomaly baseline and sync the graph DB:

```bash
curl -X POST http://localhost:8000/anomaly/train
curl -X POST http://localhost:8000/digital-twin/neo4j/sync
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend now running at http://localhost:5173.

---

## Key API Endpoints

| Area | Endpoint |
|---|---|
| Anomaly Detection | `POST /anomaly/train`, `POST /anomaly/score`, `GET /anomaly/events` |
| Threat Pipeline | `POST /threats/investigate`, `GET /threats`, `PATCH /threats/{id}/status` |
| Vulnerabilities | `GET /vulnerabilities`, `PATCH /vulnerabilities/{id}/resolve` |
| Incident Response | `POST /incident-response/execute`, `GET /incident-response/state` |
| Digital Twin | `GET /digital-twin/topology`, `POST /digital-twin/simulate`, `GET /digital-twin/neo4j/*` |
| Threat Intel (RAG) | `POST /threat-intel/seed`, `POST /threat-intel/query` |
| MITRE ATT&CK | `GET /mitre/techniques`, `GET /mitre/heatmap` |
| Risk Scoring | `GET /risk/overview`, `GET /risk/by-asset`, `GET /risk/trend` |
| Dashboard | `GET /dashboard/summary` |

Full interactive API documentation is auto-generated by FastAPI at **`/docs`**.

## Notes on Production Hardening

- Incident response actions (`block_ip`, `isolate_endpoint`) are **simulated** and logged to the audit trail — swap the function bodies in `app/incident_response/actions.py` for real firewall/EDR/SOAR API calls when integrating with production infrastructure.
- SQLite is used for zero-setup local development; swap `DATABASE_URL` in `.env` to a PostgreSQL connection string to upgrade — no application code changes are required since access goes entirely through SQLAlchemy.
- The Autoencoder is a from-scratch NumPy implementation (no PyTorch/TensorFlow dependency) to keep the container lightweight; it can be swapped for a deep learning framework model without changing the calling interface in `app/agents/anomaly_agent.py`.
- Neo4j is included specifically so the Digital Twin's asset/relationship data can be explored as a true property graph via Cypher (`http://localhost:7474`) — useful for graph/NoSQL coursework or demos, independent of the NetworkX in-memory simulation used for live attack-path scoring.