from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from typing import Dict, List

from honeyport.config import (
    ANALYSIS_WINDOW_SECONDS,
    MULTIPLE_PORT_THRESHOLD,
    REPEATED_CONNECTION_THRESHOLD,
)
from honeyport.models import ConnectionEvent


MULTIPLE_PORT_DESCRIPTION = (
    "The same source accessed multiple decoy services within a short period. "
    "This may resemble port-scanning behaviour."
)
REPEATED_CONNECTIONS_DESCRIPTION = (
    "The same source generated repeated connection attempts within a short period."
)


@dataclass(frozen=True)
class Alert:
    alert_type: str
    description: str
    source_ip: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class AnalysisResult:
    status: str
    alerts: List[Alert]


def _event_time(event: ConnectionEvent) -> datetime:
    timestamp = datetime.fromisoformat(event.timestamp)
    if timestamp.utcoffset() is None:
        raise ValueError("Connection event timestamps must include a timezone")
    return timestamp


def analyze_events(events: List[ConnectionEvent]) -> AnalysisResult:
    if not events:
        return AnalysisResult(status="NO DATA", alerts=[])

    events_by_source = defaultdict(list)
    for event in events:
        events_by_source[event.source_ip].append((_event_time(event), event))

    alerts = []
    window = timedelta(seconds=ANALYSIS_WINDOW_SECONDS)

    for source_ip in sorted(events_by_source):
        source_events = sorted(events_by_source[source_ip], key=lambda item: item[0])
        start = 0
        found_multiple_ports = False
        found_repeated_connections = False

        for end, (event_time, _) in enumerate(source_events):
            while event_time - source_events[start][0] > window:
                start += 1

            events_in_window = source_events[start : end + 1]
            if (
                not found_multiple_ports
                and len({item[1].destination_port for item in events_in_window})
                >= MULTIPLE_PORT_THRESHOLD
            ):
                found_multiple_ports = True
            if (
                not found_repeated_connections
                and len(events_in_window) >= REPEATED_CONNECTION_THRESHOLD
            ):
                found_repeated_connections = True

        if found_multiple_ports:
            alerts.append(
                Alert(
                    alert_type="MULTIPLE_PORT_ACCESS",
                    description=MULTIPLE_PORT_DESCRIPTION,
                    source_ip=source_ip,
                )
            )
        if found_repeated_connections:
            alerts.append(
                Alert(
                    alert_type="REPEATED_CONNECTIONS",
                    description=REPEATED_CONNECTIONS_DESCRIPTION,
                    source_ip=source_ip,
                )
            )

    status = "WARNING" if alerts else "NORMAL"
    return AnalysisResult(status=status, alerts=alerts)
