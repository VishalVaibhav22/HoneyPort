# HoneyPort

HoneyPort is a small, educational TCP honeypot simulation. It listens for local connection attempts on three decoy ports, records connection metadata, looks for simple suspicious patterns, and writes a session report.

This is a local learning tool, not a production intrusion detection system. Its listeners bind only to `127.0.0.1` and are not intended to be exposed to a network.

## What is a honeypot?

A honeypot is a decoy system that can help observe connection attempts. HoneyPort simulates that idea with local TCP sockets: it accepts a connection, records where it came from and which decoy port it reached, then closes the connection. It does not implement the real SSH, web, or database protocols.

## How HoneyPort works

- Three Python socket listeners run concurrently on `127.0.0.1`.
- Each accepted connection produces a UTC-timestamped event in `data/events.jsonl`.
- The current run's events are analyzed independently from older log records.
- Heuristics flag three distinct monitored ports or five total connections from one source within 60 seconds.
- On shutdown, a terminal report is printed and saved to `reports/latest_report.json`.

The alerts are indicators only. They do not identify a confirmed attacker and may produce false positives.

## Technology

- Python 3
- Python standard library only: `socket`, `threading`, `json`, `dataclasses`, and `unittest`

## Project structure

```text
HoneyPort/
├── honeyport/
│   ├── __init__.py
│   ├── __main__.py
│   ├── analyzer.py
│   ├── config.py
│   ├── listener.py
│   ├── models.py
│   ├── reporter.py
│   └── storage.py
├── scripts/
│   └── simulate_traffic.py
├── tests/
│   ├── test_analyzer.py
│   └── test_storage.py
├── data/
└── reports/
```

## Requirements

Install Python 3.8 or newer. No third-party packages are required. Run commands from the project root.

## Start HoneyPort

```text
python -m honeyport
```

Default decoys are configured in `honeyport/config.py`:

| Port  | Simulated label     |
| ----- | ------------------- |
| 2222  | SSH-like decoy      |
| 8080  | Web-like decoy      |
| 13306 | Database-like decoy |

Press `Ctrl+C` to stop the listeners and create the final report. If a port is already in use, HoneyPort prints which port could not be opened.

## Simulate local connections

Open another terminal while HoneyPort is running, from the project root:

```text
python scripts/simulate_traffic.py
```

The script makes five connections only to `127.0.0.1`, covering all three decoy ports and the repeated-connection threshold. It reports connection failures, such as when HoneyPort is not running.

## Run tests

```text
python -m unittest discover -s tests -v
```

The tests use deterministic event timestamps and temporary storage; they do not require live listeners or write to the project data directory.

## Example terminal output

```text
HoneyPort - Local Educational Honeypot
Listening only on 127.0.0.1
Decoy services:
  2222: SSH-like decoy
  8080: Web-like decoy
  3306: Database-like decoy
All listeners are running. Press Ctrl+C to stop.
[2025-01-01T12:00:00+00:00] 127.0.0.1:50123 connected to 2222 (SSH-like decoy)
```

## Example security report

```json
{
  "alerts": [
    {
      "alert_type": "MULTIPLE_PORT_ACCESS",
      "description": "The same source accessed multiple decoy services within a short period. This may resemble port-scanning behaviour.",
      "source_ip": "127.0.0.1"
    },
    {
      "alert_type": "REPEATED_CONNECTIONS",
      "description": "The same source generated repeated connection attempts within a short period.",
      "source_ip": "127.0.0.1"
    }
  ],
  "connections_by_destination_port": {
    "2222": 2,
    "8080": 2,
    "3306": 1
  },
  "connections_by_service": {
    "Database-like decoy": 1,
    "SSH-like decoy": 2,
    "Web-like decoy": 2
  },
  "generated_at": "2025-01-01T12:00:00+00:00",
  "status": "WARNING",
  "total_connections": 5,
  "unique_source_ips": 1
}
```

## Limitations and safety

- HoneyPort is an educational local simulation, not a production security product.
- It binds exclusively to `127.0.0.1`; do not change it to a public or LAN interface.
- It records connection metadata only. It does not read client payloads, collect credentials, or execute received data.
- The decoy labels do not indicate real SSH, HTTP, or MySQL protocol support.
- Detection uses simple time-window heuristics and may miss activity or raise false positives.
- Runtime logs and reports are generated locally and excluded from version control.

Repository setup and initial project upload completed.

## Project Status

Current status: Ready for Testing (Security Review Pending)
