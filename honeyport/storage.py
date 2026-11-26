import json
from pathlib import Path
import threading
from typing import Union

from honeyport.config import EVENTS_FILE
from honeyport.models import ConnectionEvent


_write_lock = threading.Lock()


def append_event(
    event: ConnectionEvent,
    file_path: Union[str, Path] = EVENTS_FILE,
) -> None:
    path = Path(file_path)
    with _write_lock:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as event_file:
            event_file.write(json.dumps(event.to_dict(), sort_keys=True) + "\n")
