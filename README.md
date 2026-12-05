# TRAPSENSE
### Adaptive Cyber Deception System with Attacker Behavior Analysis and Engagement Scoring

<p align="center">
  <strong>A Defensive Cybersecurity Project</strong>
</p>

<p align="center">
  <a href="https://trapsense-dashboard.onrender.com/">Live Dashboard</a> |
  <a href="https://trapsense-backend.onrender.com/docs">API Documentation</a> |
  <a href="https://github.com/Aishwaryapandian/TRAPSENSE">GitHub Repository</a>
</p>

---

## 1. Live Application

TRAPSENSE is deployed and accessible online.

| Component | Link |
|---|---|
| **Live Dashboard** | https://trapsense-dashboard.onrender.com/ |
| Backend API | https://trapsense-backend.onrender.com/ |
| API Documentation | https://trapsense-backend.onrender.com/docs |
| Backend Health Check | https://trapsense-backend.onrender.com/api/v1/health |

**No local installation is required to access the deployed dashboard.**

---

## 2. Project Overview

TRAPSENSE is an adaptive cyber deception system designed to monitor suspicious HTTP interactions through a simulated web environment.

The system acts as a defensive HTTP decoy that captures incoming requests, records interaction details, generates synthetic responses, and analyzes attacker behavior.

It uses rule-based behavioral analysis and an engagement scoring mechanism to evaluate observed interaction patterns.

The dashboard provides a centralized interface for monitoring decoy activity, viewing interaction logs, analyzing attacker behavior, and examining engagement scores.

---

## 3. Objectives

- Develop a simulated HTTP decoy environment for defensive cybersecurity monitoring.
- Capture and store incoming HTTP interactions.
- Generate synthetic responses for commonly probed web resources.
- Identify suspicious behavior through rule-based analysis.
- Classify attacker activity based on observed request patterns.
- Calculate engagement scores using interaction characteristics.
- Provide a dashboard for monitoring and analyzing collected telemetry.
- Explore adaptive deception response strategies.

---

## 4. Key Features

### 4.1 HTTP Decoy Service
- Simulates a web service for monitoring suspicious HTTP requests.
- Captures request methods, paths, source IP addresses, and other metadata.
- Records individual interactions for further analysis.

### 4.2 Dynamic Fake Asset Responses
Generates synthetic responses for commonly targeted resources.

| Requested Resource | Synthetic Response |
|---|---|
| `/admin` | Fake administration dashboard |
| `/login` | Fake login portal |
| `/products` | Fake product database |
| `/users` | Fake user database |
| `/orders` | Fake orders database |
| `/reports` | Fake reports dashboard |
| `/.env` | Fake configuration information |
| `/config.php` | Fake configuration information |
| `/backup.sql` | Fake database backup |
| `/uploads` | Fake file listing |

These responses contain synthetic demonstration data and do not expose real credentials, files, or sensitive information.

### 4.3 Activity Logging
- Stores each captured interaction separately.
- Displays request details through the dashboard.
- Maintains interaction records for behavioral analysis.

### 4.4 Attacker Behavior Analysis
Uses rule-based logic to analyze observed interactions and identify behavioral patterns such as:

- Reconnaissance
- Credential Discovery
- Sensitive File Discovery
- Repeated Probing
- Web Enumeration

Behavior profiles are derived from stored interaction records and grouped by attacker source IP and decoy.

### 4.5 Engagement Scoring
Calculates an engagement score using factors such as:

- Request volume
- Path exploration
- Sensitive path probes
- Interaction duration
- Repeated probing

The score represents observed interaction and engagement characteristics. It does not independently prove that an attacker was successfully deceived.

### 4.6 Adaptive Deception
Includes an adaptive response engine and a preview interface to examine response selection based on behavioral categories and engagement scores.

The adaptive preview functionality is implemented. Fully automatic profile-driven response selection during live interactions remains an area for further validation.

### 4.7 Monitoring Dashboard
The dashboard provides access to:

- Decoy monitoring
- Activity logging
- Attacker behavior analysis
- Engagement scoring
- Adaptive deception preview

---

## 5. System Architecture

```text
             Incoming HTTP Requests
                      |
                      v
              HTTP Decoy Service
                      |
                      v
             Request Capture Layer
                      |
                      v
             Dynamic Fake Responses
                      |
                      v
              Interaction Logging
                      |
                      v
                PostgreSQL
                      |
          +-----------+-----------+
          |                       |
          v                       v
   Behavior Analysis       Engagement Scoring
          |                       |
          +-----------+-----------+
                      |
                      v
              Monitoring Dashboard
                      |
                      v
             Adaptive Response Preview
```

---

## 6. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| API Communication | REST API |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| Deployment | Render |
| Security Testing | Kali Linux, cURL |

---

## 7. Database Design

TRAPSENSE uses PostgreSQL to store interaction records and derived attacker behavior profiles.

### Table: `decoy_interactions`

Stores individual HTTP interaction records.

Important information includes:
- Interaction ID
- Source IP address
- Request method
- Requested path
- HTTP status code
- Request metadata
- Timestamp
- Decoy identifier

### Table: `attacker_behavior_profiles`

Stores behavioral profiles derived from captured interaction records.

Important information includes:
- Source IP address
- Decoy identifier
- Total request count
- Unique paths
- Sensitive path count
- Behavioral categories
- Engagement score
- Profile information

**Relationship:** Multiple interaction records contribute to the behavioral profile associated with an attacker and a decoy.

---

## 8. Project Structure

```text
TRAPSENSE/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │       └── decoys/
│   │           ├── adaptive_engine.py
│   │           ├── dynamic_fake_assets.py
│   │           ├── http_decoy.py
│   │           └── manager.py
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── Dockerfile
│
├── docker-compose.yml
├── .gitignore
├── .env.example
└── README.md
```

---

## 9. Deployment and Local Development

### Live Deployment

TRAPSENSE is deployed using Render.

To use the deployed project, open:

**https://trapsense-dashboard.onrender.com/**

The frontend communicates with the deployed backend API.

**Note:** On Render's free service tier, services may become inactive after periods without requests. The first request after inactivity may take additional time while the service starts.

### Optional: Run Locally Using Docker

Local installation is only necessary for developers who want to run their own instance. It is not required to access the deployed application.

**Prerequisites:**
- Docker Desktop
- Git

**Step 1: Clone the repository**

```bash
git clone https://github.com/Aishwaryapandian/TRAPSENSE.git
cd TRAPSENSE
```

**Step 2: Configure environment variables**

Create the required environment configuration files using the provided `.env.example` files and configure the database connection and application settings.

**Step 3: Build and start the containers**

```bash
docker compose up --build -d
```

**Step 4: Check running containers**

```bash
docker compose ps
```

**Step 5: Access the local application**

- Frontend: http://localhost:5173/
- Backend API: http://localhost:8000/
- API Documentation: http://localhost:8000/docs

**Stop the containers:**

```bash
docker compose down
```

---

## 10. Testing and Validation

The project has been tested using automated backend tests and practical HTTP requests from Kali Linux.

### Automated Testing

```bash
python -m pytest backend/tests -q
```

**Test result:** 49 tests passed.

### Practical HTTP Testing

The deployed backend was tested using cURL commands.

```bash
curl -i https://trapsense-backend.onrender.com/decoy/admin
```

```bash
curl -i https://trapsense-backend.onrender.com/decoy/login
```

```bash
curl -i https://trapsense-backend.onrender.com/decoy/config.php
```

```bash
curl -i https://trapsense-backend.onrender.com/decoy/dashboard
```

### Verified Results

| Test | Observed Result |
|---|---|
| Fake admin resource | HTTP 200 |
| Fake login resource | HTTP 200 |
| Fake configuration resource | HTTP 200 |
| Unmapped dashboard resource | HTTP 404 |
| Interaction logging | Verified |
| Attacker behavior analysis | Verified |
| Engagement scoring | Verified |
| Adaptive response preview | Verified |

The live adaptive response output has been tested, but automatic selection based on continuously updated attacker profiles requires further validation.

---

## 11. Security Considerations

TRAPSENSE is designed as a defensive cybersecurity demonstration project.

- Uses synthetic demonstration data.
- Does not execute commands received through HTTP requests.
- Does not access real system files as part of its fake asset responses.
- Captures request metadata for security analysis.
- Uses controlled decoy behavior for monitoring suspicious interactions.

For unrestricted public deployment, administrative and management endpoints should be protected with appropriate authentication, authorization, and access controls.

---

## 12. Future Enhancements

- Complete automatic profile-driven adaptive response selection.
- Introduce additional synthetic web resources.
- Improve attacker behavior classification.
- Add real-time monitoring and alert notifications.
- Enhance dashboard analytics and visualizations.
- Introduce configurable deception strategies.
- Improve authentication and access control.
- Expand testing across additional attack simulation scenarios.

---

## 13. Project Information

**Project Name:** TRAPSENSE

**Full Title:** Adaptive Cyber Deception with Attacker Behavior & Effectiveness Scoring

**Project Domain:** Cybersecurity

**Project Type:** Final-Year Academic Project

**Architecture:** Web-Based Client-Server Application

---



<p align="center">
  <strong>TRAPSENSE — Observe. Analyze. Deceive. Defend.</strong>
</p>
