import re
from dataclasses import dataclass
from typing import Generator

# ---------- Data Model ----------
@dataclass
class LogEntry:
    timestamp: str
    level: str        # INFO, WARN, ERROR
    service: str
    message: str
    response_time: int | None  # in ms, None if not present

# ---------- Regex Pattern ----------
# Matches: "2024-01-15 10:00:01 ERROR auth-service Connection timeout"
LOG_PATTERN = re.compile(
    r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+'
    r'(?P<level>INFO|WARN|ERROR)\s+'
    r'(?P<service>\S+)\s+'
    r'(?P<message>.+)'
)

# Extracts response time from messages like "Response time: 45ms"
TIME_PATTERN = re.compile(r'(\d+)ms')

# ---------- Streaming Parser ----------
def parse_log_file(filepath: str) -> Generator[LogEntry, None, None]:
    """
    Generator function — reads file line by line (streaming).
    Uses 'yield' instead of 'return', so it produces one entry at a time.
    """
    with open(filepath, 'r') as f:
        for line in f:               # reads ONE line at a time — never full file
            line = line.strip()
            if not line:
                continue             # skip blank lines

            match = LOG_PATTERN.match(line)
            if not match:
                continue             # skip malformed lines

            message = match.group('message')

            # Try to extract response time from message
            time_match = TIME_PATTERN.search(message)
            response_time = int(time_match.group(1)) if time_match else None

            yield LogEntry(
                timestamp=match.group('timestamp'),
                level=match.group('level'),
                service=match.group('service'),
                message=message,
                response_time=response_time
            )

# ---------- Quick test ----------
if __name__ == '__main__':
    for entry in parse_log_file('../logs/app.log'):
        print(entry)
