import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()  # reads .env file

def get_connection():
    """Returns a PostgreSQL connection using env variables."""
    return psycopg2.connect(
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS')
    )

def insert_log_entry(entry):
    """Insert a single parsed LogEntry into the database."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO log_entries (timestamp, level, service, message, response_time)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        entry.timestamp,
        entry.level,
        entry.service,
        entry.message,
        entry.response_time
    ))

    conn.commit()
    cur.close()
    conn.close()
