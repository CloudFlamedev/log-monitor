import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import get_connection

ERROR_THRESHOLD = 2

def get_error_messages(service: str) -> list[str]:
    """Fetch actual error messages for a service from DB."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT message FROM log_entries
        WHERE level = 'ERROR' AND service = %s
    """, (service,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [row[0] for row in rows]

def check_and_alert():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT service, COUNT(*) as error_count
        FROM log_entries
        WHERE level = 'ERROR'
        GROUP BY service
        ORDER BY error_count DESC
    """)

    results = cur.fetchall()

    print("---- Error Report ----")
    for service, error_count in results:
        print(f"  {service}: {error_count} errors")

        if error_count >= ERROR_THRESHOLD:
            print(f"  ⚠ ALERT triggered for {service}!")

            # Get actual error messages for AI summary
            error_messages = get_error_messages(service)

            # Generate AI summary
            try:
                from ai.summarizer import summarize_errors
                summary = summarize_errors(service, error_messages)
                print(f"  AI Summary: {summary}")
            except Exception as e:
                summary = f"Summary unavailable: {str(e)}"
                print(f"  Summary error: {e}")

            # Save incident with summary
            cur.execute("""
                INSERT INTO incidents (service, error_count, summary)
                VALUES (%s, %s, %s)
            """, (service, error_count, summary))

    conn.commit()
    cur.close()
    conn.close()
    print("----------------------")

def show_incidents():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM incidents ORDER BY triggered_at DESC")
    rows = cur.fetchall()

    print("\n---- Incidents Log ----")
    if not rows:
        print("  No incidents recorded.")
    for row in rows:
        print(f"\n  ID:{row[0]} | {row[1]} | errors:{row[2]}")
        print(f"  Time: {row[3]}")
        print(f"  Summary: {row[4]}")

    cur.close()
    conn.close()

if __name__ == '__main__':
    check_and_alert()
    show_incidents()
