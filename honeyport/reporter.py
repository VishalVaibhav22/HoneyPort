import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, TypedDict, Union

from honeyport.analyzer import analyze_events
from honeyport.config import LATEST_REPORT_FILE
from honeyport.models import ConnectionEvent


class AlertRecord(TypedDict):
    alert_type: str
    description: str
    source_ip: str


class SecurityReport(TypedDict):
    generated_at: str
    status: str
    total_connections: int
    unique_source_ips: int
    connections_by_destination_port: Dict[str, int]
    connections_by_service: Dict[str, int]
    alerts: List[AlertRecord]


def generate_report(
    events: List[ConnectionEvent],
    report_path: Union[str, Path] = LATEST_REPORT_FILE,
) -> SecurityReport:
    analysis = analyze_events(events)
    port_counts = Counter(event.destination_port for event in events)
    service_counts = Counter(event.service_name for event in events)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": analysis.status,
        "total_connections": len(events),
        "unique_source_ips": len({event.source_ip for event in events}),
        "connections_by_destination_port": {
            str(port): port_counts[port] for port in sorted(port_counts)
        },
        "connections_by_service": {
            service: service_counts[service] for service in sorted(service_counts)
        },
        "alerts": [alert.to_dict() for alert in analysis.alerts],
    }

    print_report(report)

    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=2, sort_keys=True)
        report_file.write("\n")

    return report


def print_report(report: SecurityReport) -> None:
    print("\nHoneyPort Security Report")
    print("=========================")
    print("Overall status: {}".format(report["status"]))
    print("Total connections: {}".format(report["total_connections"]))
    print("Unique source IP addresses: {}".format(report["unique_source_ips"]))

    print("Connections by destination port:")
    port_counts = report["connections_by_destination_port"]
    if port_counts:
        for port, count in port_counts.items():
            print("  {}: {}".format(port, count))
    else:
        print("  None")

    print("Connections by decoy service:")
    service_counts = report["connections_by_service"]
    if service_counts:
        for service, count in service_counts.items():
            print("  {}: {}".format(service, count))
    else:
        print("  None")

    print("Detected suspicious activity:")
    alerts = report["alerts"]
    if alerts:
        for alert in alerts:
            print(
                "  {} from {}: {}".format(
                    alert["alert_type"], alert["source_ip"], alert["description"]
                )
            )
    else:
        print("  None detected")
