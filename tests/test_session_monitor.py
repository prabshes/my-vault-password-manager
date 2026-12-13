from web import create_app
from web.session_monitor import SessionMonitor
from threading import Event


def create_monitor_app(tmp_path):
    """Create an isolated application with a test vault."""

    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("correct-horse-test")

    app.extensions["active_session_id"] = "test-session"
    app.extensions["last_activity"] = 1_000_000.0

    return app


def test_monitor_keeps_active_session_unlocked(tmp_path, monkeypatch):
    app = create_monitor_app(tmp_path)

    monkeypatch.setattr(
        "web.routes.monotonic",
        lambda: 1_000_599.0,
    )

    monitor = SessionMonitor(app)

    assert monitor.check_once() is False
    assert app.extensions["vault_manager"].is_unlocked
    assert app.extensions["active_session_id"] == "test-session"


def test_monitor_locks_expired_session(tmp_path, monkeypatch):
    app = create_monitor_app(tmp_path)

    monkeypatch.setattr(
        "web.routes.monotonic",
        lambda: 1_000_600.0,
    )

    monitor = SessionMonitor(app)

    assert monitor.check_once() is True
    assert not app.extensions["vault_manager"].is_unlocked
    assert app.extensions["active_session_id"] is None
    assert app.extensions["last_activity"] is None


def test_monitor_thread_lifecycle(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    monitor = SessionMonitor(app, interval=0.01)

    try:
        monitor.start()

        assert monitor._thread is not None
        assert monitor._thread.is_alive()

        original_thread = monitor._thread

        # Starting twice must not create another thread.
        monitor.start()

        assert monitor._thread is original_thread

    finally:
        monitor.stop()

    assert not monitor._thread.is_alive()


def test_background_monitor_locks_expired_vault(tmp_path, monkeypatch):
    app = create_monitor_app(tmp_path)

    monkeypatch.setattr(
        "web.routes.monotonic",
        lambda: 1_000_601.0,
    )

    manager = app.extensions["vault_manager"]
    locked = Event()

    monitor = SessionMonitor(app, interval=0.01)

    original_check = monitor.check_once

    def monitored_check():
        result = original_check()

        if result:
            locked.set()

        return result

    monkeypatch.setattr(
        monitor,
        "check_once",
        monitored_check,
    )

    try:
        monitor.start()

        assert locked.wait(timeout=5)

        assert not manager.is_unlocked
        assert app.extensions["active_session_id"] is None
        assert app.extensions["last_activity"] is None

    finally:
        monitor.stop()


def test_monitor_respects_vault_lock(tmp_path, monkeypatch):
    app = create_monitor_app(tmp_path)

    monkeypatch.setattr(
        "web.routes.monotonic",
        lambda: 1_000_601.0,
    )

    manager = app.extensions["vault_manager"]
    vault_lock = app.extensions["vault_lock"]

    monitor = SessionMonitor(app, interval=0.01)

    check_started = Event()
    check_finished = Event()

    original_check = monitor.check_once

    def monitored_check():
        check_started.set()

        result = original_check()

        check_finished.set()

        return result

    monkeypatch.setattr(
        monitor,
        "check_once",
        monitored_check,
    )

    try:
        with vault_lock:
            monitor.start()

            assert check_started.wait(timeout=5)

            assert not check_finished.wait(timeout=0.1)
            assert manager.is_unlocked

        assert check_finished.wait(timeout=5)
        assert not manager.is_unlocked

    finally:
        monitor.stop()


def test_request_exception_releases_vault_lock(tmp_path, monkeypatch):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    def failing_timeout_check():
        raise RuntimeError("Simulated request failure")

    monkeypatch.setattr(
        "web.routes._enforce_session_timeout",
        failing_timeout_check,
    )

    client = app.test_client()

    import pytest

    with pytest.raises(RuntimeError):
        client.get("/api/vault/status")

    lock_available = Event()
    vault_lock = app.extensions["vault_lock"]

    def check_lock():
        if vault_lock.acquire(timeout=1):
            try:
                lock_available.set()
            finally:
                vault_lock.release()

    from threading import Thread

    thread = Thread(target=check_lock, daemon=True)
    thread.start()
    thread.join(timeout=2)

    assert lock_available.is_set()
    assert not thread.is_alive()


def test_monitor_failure_locks_vault(tmp_path, monkeypatch):
    app = create_monitor_app(tmp_path)

    manager = app.extensions["vault_manager"]
    monitor = SessionMonitor(app, interval=0.01)

    vault_locked = Event()

    original_lock = manager.lock

    def monitored_lock():
        original_lock()
        vault_locked.set()

    def failing_check():
        raise RuntimeError("Simulated monitor failure")

    monkeypatch.setattr(manager, "lock", monitored_lock)

    monkeypatch.setattr(
        monitor,
        "check_once",
        failing_check,
    )

    try:
        monitor.start()

        assert vault_locked.wait(timeout=5)

        with app.extensions["vault_lock"]:
            assert not manager.is_unlocked
            assert app.extensions["active_session_id"] is None
            assert app.extensions["last_activity"] is None

        assert monitor._thread.is_alive()

    finally:
        monitor.stop()
