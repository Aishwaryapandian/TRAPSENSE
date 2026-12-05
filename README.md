# TRAPSENSE

### Adaptive Cyber Deception System with Attacker Behavior Analysis and Engagement Scoring

---

## Overview

TRAPSENSE is a defensive cybersecurity system designed to monitor suspicious HTTP activity through an isolated decoy service.

The system captures incoming HTTP requests, generates synthetic responses, records interaction data, classifies observed attacker behavior using rule-based analysis, and calculates engagement scores based on interaction patterns.

A web-based dashboard provides centralized visibility into captured interactions, attacker behavior profiles, engagement scores, and adaptive response previews.

## Live Deployment

| Component | URL |
|---|---|
| Dashboard | https://trapsense-dashboard.onrender.com/ |
| Backend API | https://trapsense-backend.onrender.com/ |
| API Documentation | https://trapsense-backend.onrender.com/docs |
| Health Check | https://trapsense-backend.onrender.com/api/v1/health |

## Dashboard Preview

### Admin Login 

<img src="Screenshot%202026-12-06%20023117.png" width="750" alt="System Monitoring Dashboard"/>

### System Monitoring Dashboard

<img src="Screenshot%202026-12-06%20023157.png" width="750" alt="Decoy Services and Activity Logging"/>

### Decoy Services and Activity Logging

<img src="Screenshot%202026-12-06%20023241.png" width="750" alt="Attacker Behavior Analysis"/>

### Attacker Behavior Analysis

<img src="Screenshot%202026-12-06%20023317.png" width="750" alt="Engagement Scoring"/>

### Engagement Scoring

<img src="Screenshot%202026-12-06%20023402.png" width="750" alt="Adaptive Deception"/>

### Adaptive Deception

<img src="Screenshot%202026-12-06%20023443.png" width="750" alt="Additional Dashboard View"/>
**Deployment:** Render

The application uses a deployed frontend and backend with PostgreSQL persistence.

*Note: Render free-tier services may take some time to respond after periods of inactivity.*

## Features

### 1. HTTP Decoy Service

- Provides an isolated HTTP decoy endpoint.
- Captures incoming HTTP requests.
- Records request metadata, including source IP, HTTP method, requested path, user agent and response status.
- Generates synthetic responses without executing attacker-supplied commands.
- Supports controlled decoy interaction monitoring.

### 2. Dynamic Synthetic Asset Generation

Generates predefined synthetic responses for commonly requested resources.

| Requested Resource | Synthetic Response |
|---|---|
| `/admin` | Admin dashboard |
| `/login` | Login portal |
| `/products` | Product information |
| `/users` | User information |
| `/orders` | Order information |
| `/reports` | Reports resource |
| `/.env` | Synthetic configuration |
| `/config.php` | Configuration response |
| `/backup.sql` | Synthetic backup response |
| `/uploads` | Upload resource |

Unknown paths are handled through the configured fallback response mechanism.

### 3. Interaction Logging

- Stores each captured HTTP request as a separate interaction record.
- Maintains request timestamps and source information.
- Records requested paths, methods, user agents and response status codes.
- Provides interaction history through the dashboard.

### 4. Attacker Behavior Analysis

Uses rule-based analysis to derive behavioral profiles from recorded interactions.

The analysis considers:

- Total request volume
- Unique paths accessed
- Interaction duration
- Request frequency
- Sensitive-path access
- Repeated probing activity

Detected behavior categories include:

- Reconnaissance
- Credential Discovery
- Sensitive File Discovery
- Repeated Probing

### 5. Engagement Scoring

Calculates a numerical engagement score based on observed interaction characteristics.

The score breakdown includes:

- Request Volume
- Path Exploration
- Sensitive Path Probes
- Interaction Duration
- Repeated Probing

Scores are presented on a 0–100 scale through the dashboard.

The score represents observed decoy engagement and does not establish proof of successful deception.

### 6. Adaptive Deception

Provides an adaptive response preview using selected behavior categories and engagement scores.

The preview identifies a predefined response profile and displays its corresponding synthetic response.

The current implementation provides response preview functionality; it does not establish fully automatic profile-driven response selection for every live interaction.

### 7. Monitoring Dashboard

Provides a centralized interface for:

- Backend health monitoring
- Decoy service status
- Captured interaction logs
- Attacker behavior profiles
- Engagement score analysis
- Adaptive response previews

## System Architecture

```text
             Incoming HTTP Requests
                       |
                       v
              HTTP Decoy Service
                       |
                       v
           Dynamic Synthetic Responses
                       |
                       v
              Interaction Logging
                       |
                       v
                 PostgreSQL
                       |
             +---------+---------+
             |                   |
             v                   v
      Behavior Analysis    Engagement Scoring
             |                   |
             +---------+---------+
                       |
                       v
             Adaptive Response Preview
                       |
                       v
                React Dashboard
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| API Communication | REST API |
| Deployment | Render |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |
| Security Testing | Kali Linux, cURL |

## Database Design

TRAPSENSE uses PostgreSQL to persist captured interactions and derived attacker behavior profiles.

### Main Tables

**`decoy_interactions`**

Stores individual HTTP interaction records, including request metadata, source information, timestamps and response details.

**`attacker_behavior_profiles`**

Stores behavior profiles derived from recorded interactions, including behavioral metrics and detected categories.

Each interaction is stored separately, while behavior profiles are generated through rule-based analysis of the recorded data.

## Repository Structure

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
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── docker-compose.yml
├── README.md
└── .gitignore
```

## Testing and Validation

The backend implementation was tested using Pytest.

**Test result: 49 passed**

### Validation Activities

| Test Area | Validation |
|---|---|
| Decoy Service | HTTP request handling and service lifecycle |
| Interaction Logging | Request metadata persistence |
| Behavior Analysis | Rule-based profile generation |
| Engagement Scoring | Score calculation and breakdown |
| Synthetic Assets | Predefined resource response generation |
| API | Endpoint and integration testing |
| Deployment | Live backend health and API checks |
| External Testing | HTTP requests using Kali Linux and cURL |

### Test Command

```bash
python -m pytest backend/tests -q
```

## Deployment

TRAPSENSE is deployed using Render.

- Frontend dashboard hosted on Render.
- FastAPI backend hosted on Render.
- PostgreSQL used for persistent storage.
- Backend API exposed through the deployed service URL.

## Optional: Run Locally Using Docker

### Prerequisites

- Git
- Docker Desktop
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/Aishwaryapandian/TRAPSENSE.git
cd TRAPSENSE
```

### 2. Start the containers

```bash
docker compose up --build -d
```

### 3. Access the application

| Component | Local URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

### 4. Stop the containers

```bash
docker compose down
```

## Security Considerations

TRAPSENSE is designed as a defensive monitoring and cyber deception system.

- Captured requests are processed as interaction data.
- Synthetic responses are used instead of executing attacker-supplied commands.
- Request body capture is restricted by configured size limits.
- Decoy service access is controlled through configured host and network restrictions in lab mode.
- The system is intended for controlled security monitoring and experimentation.

Public deployments should use appropriate authentication, authorization, access restrictions and secure configuration for management interfaces.

## Future Development

- Extended decoy service support.
- More detailed attacker session correlation.
- Enhanced behavioral classification rules.
- Improved engagement scoring models.
- Expanded adaptive response capabilities.
- Additional dashboard analytics and visualizations.
- Enhanced authentication and access control.
