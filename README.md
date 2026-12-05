# TRAPSENSE
### Adaptive Cyber Deception with Attacker Behavior & Effectiveness Scoring

TRAPSENSE is a defensive cybersecurity research framework designed to study, deploy, and evaluate active cyber deception mechanisms. Rather than relying solely on static boundary defenses, TRAPSENSE investigates how dynamic, adaptive deception topologies—such as emulated bait services, deceptive tokens, and responsive decoy environments—can detect unauthorized network exploration, characterize threat actor behaviors, and quantify deception effectiveness.

---

## Architecture Overview

```mermaid
graph TD
    Attacker[Adversary / Threat Actor] -->|Probes / Interacts| DecoyMesh[Decoy Services & Honey-Assets]
    Attacker -.->|Direct API Traffic| APIGateway[FastAPI Gateway /api/v1]

    subgraph Backend [TRAPSENSE Backend - FastAPI]
        APIGateway --> Core[Core Engine & Config]
        DecoyMesh --> Telemetry[Activity Logging & Ingestion]
        Telemetry --> Storage[(PostgreSQL Database)]
        Telemetry --> Analysis[Attacker Behavior Analysis]
        Analysis --> Scoring[Effectiveness Scoring Engine]
        Scoring --> Adaptive[Adaptive Deception Controller]
        Adaptive -.->|Reconfigures / Mutates| DecoyMesh
    end

    subgraph Frontend [TRAPSENSE Frontend - React.js]
        DashboardUI[Monitoring Dashboard & Controls]
        DashboardUI -->|REST API / WebSocket| APIGateway
    end
```

### Modular Subsystems

1. **Decoy Services (`backend/app/services/decoys`)**  
   Manages low- and medium-interaction decoys (SSH, HTTP, SMB, Database listeners) and synthetic honey-tokens.
2. **Activity Logging (`backend/app/services/logging`)**  
   High-fidelity event capture and sessionization of attacker interactions with decoy services.
3. **Attacker Behavior Analysis (`backend/app/services/analysis`)**  
   Tactical progression modeling, heuristic behavioral profiling, and MITRE ATT&CK technique mapping.
4. **Deception Effectiveness Scoring (`backend/app/services/scoring`)**  
   Formulates mathematical metrics evaluating dwell time expansion, engagement depth, and alert fidelity.
5. **Adaptive Deception (`backend/app/services/adaptive`)**  
   Closed-loop decision engine that dynamically adapts decoy configurations based on real-time behavior scores.
6. **Persistence Layer (`backend/app/models`, `PostgreSQL`)**  
   Relational data store for interaction telemetry, session state, decoy topology, and scoring history.
7. **Monitoring Dashboard (`frontend/src/modules/dashboard`)**  
   Operator visibility into active decoys, live event streams, behavioral heuristics, and effectiveness scores.

---

## Directory Structure

```
TRAPSENSE/
├── .env.example                  # Stack-level environment variables template
├── .gitignore                    # Git ignore specifications (Python, Node, OS, Logs)
├── docker-compose.yml            # Multi-container orchestration (FastAPI, React, PostgreSQL)
├── README.md                     # Project documentation and architectural overview
│
├── backend/                      # Python FastAPI Backend Service
│   ├── .env.example              # Backend environment template
│   ├── Dockerfile                # Backend containerization file
│   ├── pyproject.toml            # Project packaging specification
│   ├── requirements.txt          # Python dependencies
│   ├── app/
│   │   ├── __init__.py           # Package marker
│   │   ├── main.py               # Application entry point, lifespan, CORS, and root endpoints
│   │   ├── core/                 # Core utilities
│   │   │   ├── __init__.py
│   │   │   ├── config.py         # Pydantic Settings and environment configuration
│   │   │   ├── database.py       # SQLAlchemy async database session manager
│   │   │   └── logging.py        # Structured logging configuration
│   │   ├── api/                  # API routing layer
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py     # Aggregates versioned routes
│   │   │       └── endpoints/
│   │   │           ├── __init__.py
│   │   │           └── health.py # Service health verification endpoint
│   │   ├── models/               # SQLAlchemy ORM declarative models
│   │   │   └── __init__.py       # Base declarative class
│   │   ├── schemas/              # Pydantic request and response schemas
│   │   │   ├── __init__.py
│   │   │   └── health.py         # HealthResponse data schema
│   │   └── services/             # Modular business logic domain subsystems
│   │       ├── __init__.py
│   │       ├── decoys/           # Decoy services management
│   │       │   └── __init__.py
│   │       ├── logging/          # Telemetry and activity log ingestion
│   │       │   └── __init__.py
│   │       ├── analysis/         # Attacker behavioral analysis
│   │       │   └── __init__.py
│   │       ├── scoring/          # Deception effectiveness scoring engine
│   │       │   └── __init__.py
│   │       └── adaptive/         # Adaptive deception policy engine
│   │           └── __init__.py
│   └── tests/                    # Backend test suite
│       ├── __init__.py
│       ├── conftest.py           # Pytest test fixtures
│       └── test_health.py        # Health and status test cases
│
└── frontend/                     # React.js Frontend Application
    ├── .env.example              # Frontend environment template
    ├── Dockerfile                # Frontend development container
    ├── index.html                # HTML entry document
    ├── package.json              # NPM package metadata and scripts
    ├── vite.config.js            # Vite build tool and API proxy configuration
    ├── public/
    │   └── shield.svg            # Application icon
    └── src/
        ├── main.jsx              # React DOM render entry point
        ├── App.jsx               # Application root shell with navigation and health monitoring
        ├── App.css               # Application layout and component styling
        ├── index.css             # Base reset and theme styling
        ├── api/                  # API client layer
        │   ├── client.js         # HTTP fetch wrapper
        │   └── health.js         # Backend health API connector
        ├── components/           # Reusable UI components
        │   └── common/
        │       ├── Header.jsx    # System header with branding and live status
        │       └── StatusBadge.jsx # Service connectivity status badge
        └── modules/              # Modular feature interfaces
            ├── dashboard/        # Operational monitoring dashboard
            ├── decoys/           # Decoy services configuration view
            ├── logs/             # Activity and telemetry logs view
            ├── analysis/         # Attacker behavior analysis view
            ├── scoring/          # Effectiveness scoring metrics view
            └── adaptive/         # Adaptive deception policy view
```

---

## Getting Started

### Prerequisites

- **Python**: Version 3.11 or higher (Python 3.12+ recommended)
- **Node.js**: Version 18.x or higher (Node 20+ LTS recommended) and npm
- **Docker & Docker Compose** *(Optional, for containerized run)*

---

### Backend Setup

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   ```

5. **Start the backend development server**:
   ```bash
   uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```

   - **Interactive Swagger API Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - **ReDoc Documentation**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
   - **Health Check**: [http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)

6. **Run Backend Tests**:
   ```bash
   pytest
   ```

---

### Frontend Setup

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   ```

4. **Start the frontend development server**:
   ```bash
   npm run dev
   ```

   - **Web Interface**: [http://localhost:5173](http://localhost:5173)

---

### Running with Docker Compose

To spin up the entire stack (FastAPI backend, React frontend, and PostgreSQL):

```bash
docker compose up --build
```

---

## Planned Development Roadmap

- [ ] **Decoy Services (`app.services.decoys`)**: Implement low-interaction emulation endpoints and synthetic honeypot listeners.
- [ ] **Activity Logging (`app.services.logging`)**: Build real-time audit logging and payload capture for decoy interactions.
- [ ] **Behavior Analysis (`app.services.analysis`)**: Implement session tracking, interaction sequencing, and ATT&CK mapping.
- [ ] **Effectiveness Scoring (`app.services.scoring`)**: Formulate mathematical models for attacker dwell time, deception credibility, and engagement scoring.
- [ ] **Adaptive Deception Engine (`app.services.adaptive`)**: Build dynamic reconfiguration loops that adjust decoy placement based on threat activity.
- [ ] **Persistence Integration (`PostgreSQL`)**: Implement SQLAlchemy declarative models and Alembic database migrations.
- [ ] **Monitoring Dashboard UI**: Expand the React dashboard with real-time telemetry, session replays, and scoring visualizers.

---

## Research Scope & Defensive Purpose

TRAPSENSE is engineered exclusively for defensive cybersecurity research, threat analysis, and deception engineering evaluation. The architecture is intentionally decoupled to allow independent empirical testing of deception models against authorized testing scenarios.
