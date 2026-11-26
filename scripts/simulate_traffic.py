import socket
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from honeyport.config import DECOY_SERVICES, HOST  # noqa: E402


def main() -> int:
    ports = list(DECOY_SERVICES)
    connection_sequence = [ports[0], ports[1], ports[2], ports[0], ports[1]]
    failures = 0

    for attempt, port in enumerate(connection_sequence, start=1):
        service_name = DECOY_SERVICES[port]
        print(
            "Simulation {}: connecting to {}:{} ({})".format(
                attempt, HOST, port, service_name
            ),
            flush=True,
        )
        try:
            with socket.create_connection((HOST, port), timeout=2):
                pass
        except OSError as error:
            failures += 1
            print("  Connection failed: {}".format(error))

    if failures:
        print(
            "Simulation finished with {} failed connection(s). "
            "Make sure HoneyPort is running.".format(failures),
            file=sys.stderr,
        )
        return 1

    print("Simulation complete. Both detection thresholds should be met.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
