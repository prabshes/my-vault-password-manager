"""Background inactivity monitoring for the web vault."""

from threading import Event, Thread

from flask import Flask

from web.routes import _enforce_session_timeout


class SessionMonitor:
    """Monitor and lock inactive vault sessions."""

    def __init__(
        self,
        app: Flask,
        interval: float = 1.0,
    ):
        self.app = app
        self.interval = interval
        self._stop_event = Event()
        self._thread: Thread | None = None

    def check_once(self) -> bool:
        """Check and enforce the current session timeout."""

        with self.app.app_context():
            with self.app.extensions["vault_lock"]:
                return _enforce_session_timeout()

    def _run(self) -> None:
        """Periodically check for expired vault sessions."""

        while not self._stop_event.wait(self.interval):
            try:
                self.check_once()
            except Exception:
                self.app.logger.exception("Vault session monitor check failed.")

                with self.app.app_context():
                    with self.app.extensions["vault_lock"]:
                        from web.routes import _lock_active_vault

                        _lock_active_vault()

    def start(self) -> None:
        """Start the background inactivity monitor."""

        if self._thread is not None and self._thread.is_alive():
            return

        self._stop_event.clear()

        self._thread = Thread(
            target=self._run,
            name="vault-session-monitor",
            daemon=True,
        )

        self._thread.start()

    def stop(self) -> None:
        """Request the background monitor to stop."""

        self._stop_event.set()

        if self._thread is not None:
            self._thread.join(timeout=5)
