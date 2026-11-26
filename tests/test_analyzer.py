import unittest
from datetime import datetime, timedelta, timezone

from honeyport.analyzer import analyze_events
from honeyport.models import ConnectionEvent


BASE_TIME = datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc)


def make_event(
    source_ip: str,
    destination_port: int,
    seconds_after_base: int = 0,
) -> ConnectionEvent:
    return ConnectionEvent(
        source_ip=source_ip,
        source_port=40000 + seconds_after_base,
        destination_port=destination_port,
        service_name="test decoy",
        timestamp=(BASE_TIME + timedelta(seconds=seconds_after_base)).isoformat(),
    )


class AnalyzerTests(unittest.TestCase):
    def test_empty_event_list_returns_no_data(self) -> None:
        result = analyze_events([])

        self.assertEqual(result.status, "NO DATA")
        self.assertEqual(result.alerts, [])

    def test_normal_activity_does_not_generate_alerts(self) -> None:
        result = analyze_events(
            [make_event("127.0.0.1", 2222), make_event("127.0.0.1", 2222, 10)]
        )

        self.assertEqual(result.status, "NORMAL")
        self.assertEqual(result.alerts, [])

    def test_three_distinct_ports_trigger_multiple_port_alert(self) -> None:
        result = analyze_events(
            [
                make_event("127.0.0.1", 2222),
                make_event("127.0.0.1", 8080, 10),
                make_event("127.0.0.1", 3306, 20),
            ]
        )

        self.assertEqual(
            [alert.alert_type for alert in result.alerts], ["MULTIPLE_PORT_ACCESS"]
        )

    def test_five_connections_trigger_repeated_connections_alert(self) -> None:
        events = [make_event("127.0.0.1", 2222, second) for second in range(5)]

        result = analyze_events(events)

        self.assertIn(
            "REPEATED_CONNECTIONS", [alert.alert_type for alert in result.alerts]
        )

    def test_events_outside_window_do_not_trigger_alerts(self) -> None:
        events = [
            make_event("127.0.0.1", 2222, 0),
            make_event("127.0.0.1", 8080, 61),
            make_event("127.0.0.1", 3306, 122),
            make_event("127.0.0.1", 2222, 183),
            make_event("127.0.0.1", 8080, 244),
        ]

        result = analyze_events(events)

        self.assertEqual(result.status, "NORMAL")
        self.assertEqual(result.alerts, [])

    def test_sources_are_analyzed_independently(self) -> None:
        events = [
            make_event("192.0.2.10", 2222),
            make_event("192.0.2.10", 8080, 1),
            make_event("192.0.2.10", 3306, 2),
            make_event("192.0.2.11", 2222),
            make_event("192.0.2.11", 2222, 1),
        ]

        result = analyze_events(events)

        self.assertEqual(
            [(alert.alert_type, alert.source_ip) for alert in result.alerts],
            [("MULTIPLE_PORT_ACCESS", "192.0.2.10")],
        )


if __name__ == "__main__":
    unittest.main()
