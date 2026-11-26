from pathlib import Path


HOST = "127.0.0.1"
DECOY_SERVICES = {
    2222: "SSH-like decoy",
    8080: "Web-like decoy",
    13306: "Database-like decoy",
}

ANALYSIS_WINDOW_SECONDS = 60
MULTIPLE_PORT_THRESHOLD = 3
REPEATED_CONNECTION_THRESHOLD = 5
SOCKET_TIMEOUT_SECONDS = 0.5

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = PROJECT_ROOT / "reports"
EVENTS_FILE = DATA_DIR / "events.jsonl"
LATEST_REPORT_FILE = REPORTS_DIR / "latest_report.json"
