# TRAPSENSE
### Adaptive Cyber Deception with Attacker Behavior & Effectiveness Scoring

**TRAPSENSE** is a defensive cybersecurity research project that implements an adaptive HTTP honeypot to observe suspicious web requests, analyze attacker behavior, and evaluate interaction activity through a rule-based scoring mechanism.

The system provides a controlled decoy web service that captures incoming HTTP interactions, stores request information, classifies suspicious behavior, and generates attacker engagement scores. A React-based monitoring dashboard allows users to view interaction logs, behavioral profiles, scoring results, and adaptive deception responses.

---

## Project Overview

Traditional security monitoring often focuses on detecting known malicious activity. TRAPSENSE explores an additional defensive approach: **cyber deception**.

Instead of exposing real application resources, TRAPSENSE presents a controlled HTTP decoy that responds with synthetic content. Incoming requests are recorded and analyzed to identify patterns such as reconnaissance, credential discovery, and sensitive file discovery.

The project uses deterministic, rule-based analysis rather than machine learning.

## Key Features

### 1. Adaptive HTTP Decoy
- Provides a controlled HTTP decoy service.
- Captures incoming HTTP requests and request metadata.
- Generates synthetic responses based on configured deception rules.
- Supports controlled lab-mode network access.
- Does not execute attacker-supplied commands or access real host files.

### 2. Interaction Logging
- Records individual HTTP interactions.
- Stores source IP addresses, request methods, requested paths, response status codes, timestamps, and request metadata.
- Uses a bounded request-body capture mechanism.
- Persists interaction records in PostgreSQL.

### 3. Attacker Behavior Analysis
- Groups interactions by source IP address.
- Applies deterministic, rule-based behavioral classification.
- Identifies suspicious activity patterns, including:
  - Reconnaissance
  - Credential Discovery
  - Sensitive File Discovery
  - Repeated Probing
  - Web Enumeration
- Generates behavioral profiles from recorded interaction data.

### 4. Attacker Engagement Scoring
- Calculates an engagement score on a scale of 0–100.
- Evaluates interaction characteristics using scoring components.
- Provides an interpretation of observed activity.
- Helps compare attacker interaction patterns.

### 5. Adaptive Deception Engine
- Uses behavioral classifications and configured rules to select synthetic responses.
- Supports configurable deception profiles.
- Adjusts decoy response behavior according to detected interaction patterns.

### 6. Monitoring Dashboard
- Displays decoy service status.
- Presents recorded interaction information.
- Displays attacker behavior profiles.
- Shows engagement scores and analysis results.
- Provides interfaces for decoy management and adaptive configuration.

---

## System Architecture

```text
             Incoming HTTP Requests
                       |
                       v
              Adaptive HTTP Decoy
                       |
                       v
              Interaction Logging
                       |
                       v
                 PostgreSQL
                       |
                       v
            Attacker Behavior Analysis
                       |
                       v
              Rule-Based Classification
                       |
                       v
             Engagement Scoring
                       |
                       v
             Adaptive Response Engine
                       |
                       v
              React Monitoring UI
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React.js, Vite, JavaScript |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| API Communication | REST API |
| Containerization | Docker |
| Orchestration | Docker Compose |
| Testing | Pytest |
| Development Tools | Git, GitHub, VS Code |

---

## Database Design

TRAPSENSE uses PostgreSQL for persistent storage.

### 1. `decoy_interactions`

Stores individual requests received by the HTTP decoy.

Important information includes:
- Interaction ID
- Source IP address
- HTTP method
- Requested path
- Response status code
- Timestamp
- Request metadata

Each incoming request is stored as a separate interaction record.

### 2. `attacker_behavior_profiles`

Stores derived behavioral profiles for observed source IP addresses.

The profiles are generated from recorded interaction data and include behavioral classifications and related analysis information.

**Relationship:** Individual interaction records provide the underlying data used to analyze and derive attacker behavior profiles.

---

## Project Structure

```text
TRAPSENSE/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       └── endpoints/
│   │   │           ├── adaptive.py
│   │   │           ├── analysis.py
│   │   │           ├── decoys.py
│   │   │           ├── health.py
│   │   │           └── scoring.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   └── logging.py
│   │   │
│   │   ├── models/
│   │   │   ├── attacker_behavior.py
│   │   │   └── decoy_interaction.py
│   │   │
│   │   ├── schemas/
│   │   └── services/
│   │       ├── adaptive/
│   │       ├── analysis/
│   │       │   ├── analyzer.py
│   │       │   └── classifier.py
│   │       ├── decoys/
│   │       │   ├── adaptive_engine.py
│   │       │   ├── http_decoy.py
│   │       │   └── manager.py
│   │       └── scoring/
│   │           └── scorer.py
│   │
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   └── modules/
│   │       ├── adaptive/
│   │       ├── analysis/
│   │       ├── dashboard/
│   │       ├── decoys/
│   │       └── scoring/
│   ├── Dockerfile
│   └── package.json
│
├── .env.example
├── .gitignore
├── docker-compose.yml
├── trapsense-proxy.js
└── README.md
```

---

## Installation and Setup

### Prerequisites

- Python 3.11 or later
- Node.js 18 or later
- npm
- Docker Desktop
- Git

### Option 1: Run with Docker Compose (Recommended)

**1. Clone the repository**

```bash
git clone https://github.com/Aishwaryapandian/TRAPSENSE.git
cd TRAPSENSE
```

**2. Configure environment variables**

Windows CMD:

```cmd
copy .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Edit `.env` and configure the required PostgreSQL credentials and other environment settings.

Never commit your private `.env` file.

**3. Start the application**

```bash
docker compose up --build
```

**4. Access the application**

| Service | Local URL |
|---|---|
| Frontend Dashboard | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger API Docs | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/api/v1/health |

The HTTP decoy lab listener uses port `8080` and the configured host-only lab network address.

### Option 2: Run Backend and Frontend Separately

**Backend**

```cmd
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Configure the backend environment and database connection, then start:

```cmd
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Frontend**

Open another terminal:

```cmd
cd frontend
npm install
npm run dev
```

Access the frontend at:

http://localhost:5173

---

## Testing

TRAPSENSE includes a Pytest test suite covering the backend functionality.

Run the tests from the backend directory:

```cmd
cd backend
pytest tests -q
```

The test suite covers:
- HTTP decoy behavior
- Interaction handling
- Attacker behavior analysis
- Adaptive deception rules
- Scoring calculations
- API health and endpoint behavior

---

## Security Considerations

TRAPSENSE is intended for authorized cybersecurity research and controlled laboratory demonstrations.

- Run the decoy in an isolated or controlled test environment.
- Do not expose management APIs to untrusted networks.
- The current management API does not implement authentication and is not ready for unrestricted public deployment.
- Use private environment variables for database credentials.
- Avoid storing sensitive credentials or personal information in captured request metadata.
- Configure network access and firewall restrictions before enabling lab mode.

---

## Future Enhancements

- API authentication and role-based access control.
- Improved request metadata redaction.
- Additional decoy service types.
- Advanced behavioral analytics.
- MITRE ATT&CK mapping.
- Real-time dashboard updates.
- Extended reporting and visualization.
- Secure cloud deployment.

---

## Project Information

**Project Name:** TRAPSENSE

**Title:** Adaptive Cyber Deception with Attacker Behavior & Effectiveness Scoring

**Domain:** Cybersecurity – Cyber Deception and Threat Monitoring

**Project Type:** Final-Year Academic Project

**Approach:** Rule-Based Behavioral Analysis

**Repository:** https://github.com/Aishwaryapandian/TRAPSENSE

---

*TRAPSENSE — Observe. Analyze. Adapt. Defend.*

Developed for educational, research, and defensive cybersecurity demonstration purposes.
