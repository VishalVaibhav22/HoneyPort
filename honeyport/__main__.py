import sys
import threading
import time
from typing import List

from honeyport.config import DECOY_SERVICES, HOST
from honeyport.listener import DecoyListener, ListenerStartupError
from honeyport.models import ConnectionEvent
from honeyport.reporter import generate_report
from honeyport.storage import append_event


def main() -> int:
    events: List[ConnectionEvent] = []
    events_lock = threading.Lock()
    listeners = []
    exit_code = 0

    def record_event(event: ConnectionEvent) -> None:
        with events_lock:
            events.append(event)

        try:
            append_event(event)
        except OSError as error:
            print("Could not save connection event: {}".format(error), file=sys.stderr)

        print(
            "[{}] {}:{} connected to {} ({})".format(
                event.timestamp,
                event.source_ip,
                event.source_port,
                event.destination_port,
                event.service_name,
            ),
            flush=True,
        )

    print("HoneyPort - Local Educational Honeypot")
    print("Listening only on {}".format(HOST))
    print("Decoy services:")
    for port, service_name in DECOY_SERVICES.items():
        print("  {}: {}".format(port, service_name))

    try:
        for port, service_name in DECOY_SERVICES.items():
            listener = DecoyListener(port, service_name, record_event)
            listener.start()
            listeners.append(listener)

        print("All listeners are running. Press Ctrl+C to stop.")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping HoneyPort...")
    except ListenerStartupError as error:
        print(str(error), file=sys.stderr)
        exit_code = 1
    finally:
        for listener in listeners:
            listener.stop()

        try:
            generate_report(events)
            print("Report saved to reports/latest_report.json")
        except (OSError, ValueError) as error:
            print("Could not generate security report: {}".format(error), file=sys.stderr)
            return 1

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
