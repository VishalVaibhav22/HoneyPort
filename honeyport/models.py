from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Dict


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class ConnectionEvent:
    source_ip: str
    source_port: int
    destination_port: int
    service_name: str
    timestamp: str = field(default_factory=utc_timestamp)

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)
