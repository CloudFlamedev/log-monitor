import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from parser.log_parser import parse_log_file
from db.database import insert_log_entry

def ingest(filepath: str):
    count = 0
    for entry in parse_log_file(filepath):
        insert_log_entry(entry)
        count += 1
        print(f"Inserted [{entry.level}] {entry.service} - {entry.message}")
    print(f"\nDone. {count} entries inserted.")

if __name__ == '__main__':
    ingest('logs/app.log')
