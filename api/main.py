import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, Query
from db.database import get_connection
from db.ingest import ingest
from alerting.alert_engine import check_and_alert

app = FastAPI(title="Log Monitor API")

# ---------- GET /logs ----------
@app.get("/logs")
def get_logs(level: str = Query(None, description="Filter by level: INFO, WARN, ERROR")):
    """Fetch all logs, optionally filtered by level."""
    conn = get_connection()
    cur = conn.cursor()

    if level:
        cur.execute("""
            SELECT id, timestamp, level, service, message, response_time
            FROM log_entries
            WHERE level = %s
            ORDER BY timestamp DESC
        """, (level.upper(),))
    else:
        cur.execute("""
            SELECT id, timestamp, level, service, message, response_time
            FROM log_entries
            ORDER BY timestamp DESC
        """)

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "id": r[0],
            "timestamp": str(r[1]),
            "level": r[2],
            "service": r[3],
            "message": r[4],
            "response_time": r[5]
        }
        for r in rows
    ]

# ---------- GET /incidents ----------
@app.get("/incidents")
def get_incidents():
    """Fetch all triggered incidents."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM incidents ORDER BY triggered_at DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "id": r[0],
            "service": r[1],
            "error_count": r[2],
            "triggered_at": str(r[3]),
            "summary": r[4]
        }
        for r in rows
    ]

# ---------- POST /ingest ----------
@app.post("/ingest")
def trigger_ingest():
    """Trigger log ingestion + alert check."""
    ingest('logs/app.log')
    check_and_alert()
    return {"status": "done", "message": "Ingestion and alert check complete"}

# ---------- GET / ----------
@app.get("/")
def root():
    return {"status": "Log Monitor is running"}
