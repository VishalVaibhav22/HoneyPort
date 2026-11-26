import socket
import sys
import threading
from typing import Callable, Optional

from honeyport.config import HOST, SOCKET_TIMEOUT_SECONDS
from honeyport.models import ConnectionEvent


class ListenerStartupError(Exception):
    def __init__(self, port: int, reason: OSError) -> None:
        self.port = port
        self.reason = reason
        super().__init__("Could not start listener on port {}: {}".format(port, reason))


class DecoyListener:
    def __init__(
        self,
        port: int,
        service_name: str,
        event_handler: Callable[[ConnectionEvent], None],
    ) -> None:
        self.port = port
        self.service_name = service_name
        self.event_handler = event_handler
        self._stop_event = threading.Event()
        self._server_socket: Optional[socket.socket] = None
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            server_socket.bind((HOST, self.port))
            server_socket.listen()
            server_socket.settimeout(SOCKET_TIMEOUT_SECONDS)
        except OSError as error:
            server_socket.close()
            raise ListenerStartupError(self.port, error)

        self._server_socket = server_socket
        self._thread = threading.Thread(
            target=self._serve,
            name="honeyport-{}".format(self.port),
            daemon=True,
        )
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join()
        if self._server_socket is not None:
            self._server_socket.close()
            self._server_socket = None

    def _serve(self) -> None:
        server_socket = self._server_socket
        if server_socket is None:
            return

        while not self._stop_event.is_set():
            try:
                client_socket, _ = server_socket.accept()
            except socket.timeout:
                continue
            except OSError as error:
                if not self._stop_event.is_set():
                    print(
                        "Listener on port {} stopped unexpectedly: {}".format(
                            self.port, error
                        ),
                        file=sys.stderr,
                    )
                break

            with client_socket:
                try:
                    source_ip, source_port = client_socket.getpeername()
                    _, destination_port = client_socket.getsockname()
                    event = ConnectionEvent(
                        source_ip=source_ip,
                        source_port=source_port,
                        destination_port=destination_port,
                        service_name=self.service_name,
                    )
                    self.event_handler(event)
                except OSError as error:
                    print(
                        "Could not record connection on port {}: {}".format(
                            self.port, error
                        ),
                        file=sys.stderr,
                    )
