# AI-Powered Production Log Monitoring & Alerting System

A production-grade log monitoring system built with Python, PostgreSQL, Docker, Jenkins CI/CD, and Gemini AI.

## Architecture
```
app.log → Streaming Parser → PostgreSQL → Alert Engine → Gemini AI Summary
                                    ↓
                              FastAPI REST API
                                    ↓
                         Docker + Jenkins CI/CD
```

## Features

- **Streaming Log Parser** — reads large log files line by line without loading into memory
- **PostgreSQL Storage** — stores structured log entries and triggered incidents
- **Alert Engine** — triggers alerts when error threshold is exceeded per service
- **Gemini AI Summaries** — AI-generated incident summaries with root cause and action items
- **FastAPI REST API** — HTTP endpoints to query logs and incidents
- **Docker + Compose** — fully containerized app and database
- **Jenkins CI/CD** — automated test, build, and deploy pipeline

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Web Framework | FastAPI + Uvicorn |
| Database | PostgreSQL 16 |
| AI | Google Gemini 2.5 Flash |
| Containerization | Docker + Docker Compose |
| CI/CD | Jenkins |
| DB Driver | psycopg2 |

## Project Structure
```
log-monitor/
├── parser/
│   └── log_parser.py       # Streaming log parser
├── db/
│   ├── schema.sql          # PostgreSQL table definitions
│   ├── database.py         # DB connection + insert logic
│   └── ingest.py           # Wires parser to database
├── alerting/
│   └── alert_engine.py     # Threshold-based alert engine
├── api/
│   └── main.py             # FastAPI REST endpoints
├── ai/
│   └── summarizer.py       # Gemini AI error summarizer
├── logs/
│   └── app.log             # Sample log file
├── Dockerfile
├── docker-compose.yml
├── Jenkinsfile
└── requirements.txt
```

## Setup & Installation

### Prerequisites
- Python 3.12+
- PostgreSQL 16
- Docker + Docker Compose
- Jenkins
- Gemini API Key

### 1. Clone the repository
```bash
git clone https://github.com/CloudFlamedev/log-monitor.git
cd log-monitor
```

### 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment variables
```bash
cp .env.example .env
# Edit .env with your values
```

`.env` file:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=logmonitor
DB_USER=loguser
DB_PASS=logpass123
GEMINI_API_KEY=your_gemini_api_key
```

### 4. Setup PostgreSQL
```bash
sudo -u postgres psql
```
```sql
CREATE DATABASE logmonitor;
CREATE USER loguser WITH PASSWORD 'logpass123';
GRANT ALL PRIVILEGES ON DATABASE logmonitor TO loguser;
\q
```
```bash
sudo -u postgres psql -d logmonitor -f db/schema.sql
sudo -u postgres psql -d logmonitor -c "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO loguser;"
sudo -u postgres psql -d logmonitor -c "GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO loguser;"
```

### 5. Run locally
```bash
# Ingest logs
python3 db/ingest.py

# Run alert engine
python3 alerting/alert_engine.py

# Start API server
uvicorn api.main:app --reload
```

### 6. Run with Docker
```bash
docker compose up --build
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/logs` | Fetch all log entries |
| GET | `/logs?level=ERROR` | Filter logs by level |
| GET | `/incidents` | Fetch all triggered incidents |
| POST | `/ingest` | Trigger log ingestion + alert check |

### Example Response — `/incidents`
```json
[
  {
    "id": 1,
    "service": "auth-service",
    "error_count": 2,
    "triggered_at": "2026-03-17 14:22:55",
    "summary": "The auth-service is experiencing a critical outage due to SSL certificate expiry and database connection refusal. Immediate action required to renew the certificate and restore connectivity."
  }
]
```

## CI/CD Pipeline (Jenkins)

The Jenkins pipeline runs automatically with 5 stages:
```
Checkout → Test Parser → Build Docker Image → Deploy → Health Check
```

To run Jenkins:
```bash
cd ~/jenkins
java -jar jenkins.war --httpPort=8080
```

Open `http://localhost:8080` → `log-monitor` job → **Build Now**

## How It Works

### 1. Streaming Parser
Reads log files line by line using Python generators — never loads the entire file into memory. Each line is parsed using regex into a structured `LogEntry` dataclass.

### 2. Alert Engine
Queries PostgreSQL for error counts per service. If a service exceeds the threshold (default: 2 errors), an alert is triggered and an incident is saved to the database.

### 3. Gemini AI Summary
When an alert triggers, the actual error messages are sent to Gemini AI with a DevOps-focused prompt. The AI returns a 2-3 sentence summary explaining what went wrong, severity, and recommended action.

### 4. FastAPI
Exposes REST endpoints to query log entries and incidents. Auto-generated Swagger UI available at `http://localhost:8000/docs`.

### 5. Docker Compose
Two containers: `logmonitor-app` (FastAPI) and `logmonitor-db` (PostgreSQL). The app container waits for the DB health check before starting.

## Sample AI-Generated Incident Summary

> *"The payment-service is critically failing to communicate with the external payment gateway, indicating issues with either network connectivity (5000ms timeout) or the gateway's responsiveness (3000ms timeout). This is an extremely critical incident, directly impacting revenue and user experience. Immediate action involves verifying network reachability to the payment gateway and checking the gateway's status page, escalating to their support if the issue persists."*

## License
MIT
