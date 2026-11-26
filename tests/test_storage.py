import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from honeyport.models import ConnectionEvent
from honeyport.storage import append_event


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.event_path = Path(self.temp_directory.name) / "nested" / "events.jsonl"
        self.event = ConnectionEvent(
            source_ip="127.0.0.1",
            source_port=45678,
            destination_port=2222,
            service_name="SSH-like decoy",
            timestamp="2025-01-01T12:00:00+00:00",
        )

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_event_is_converted_to_json(self) -> None:
        self.assertEqual(
            self.event.to_dict(),
            {
                "source_ip": "127.0.0.1",
                "source_port": 45678,
                "destination_port": 2222,
                "service_name": "SSH-like decoy",
                "timestamp": "2025-01-01T12:00:00+00:00",
            },
        )

    def test_default_event_timestamp_is_timezone_aware_utc(self) -> None:
        event = ConnectionEvent(
            source_ip="127.0.0.1",
            source_port=45678,
            destination_port=2222,
            service_name="SSH-like decoy",
        )

        self.assertEqual(
            datetime.fromisoformat(event.timestamp).utcoffset().total_seconds(), 0
        )

    def test_events_are_appended_as_readable_json_lines(self) -> None:
        append_event(self.event, self.event_path)
        append_event(self.event, self.event_path)

        lines = self.event_path.read_text(encoding="utf-8").splitlines()
        records = [json.loads(line) for line in lines]

        self.assertEqual(len(lines), 2)
        self.assertEqual(records, [self.event.to_dict(), self.event.to_dict()])


if __name__ == "__main__":
    unittest.main()
