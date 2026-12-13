bind = "127.0.0.1:5000"
workers = 1
worker_class = "sync"
timeout = 30
accesslog = "-"
errorlog = "-"
control_socket_disable = True


def post_worker_init(worker):
    """Start the inactivity monitor inside the Gunicorn worker."""

    from web.session_monitor import SessionMonitor

    app = worker.wsgi

    monitor = SessionMonitor(app, interval=1.0)

    app.extensions["session_monitor"] = monitor

    monitor.start()

    worker.log.info("Vault session monitor started.")


def worker_exit(server, worker):
    """Stop the inactivity monitor during worker shutdown."""

    app = getattr(worker, "wsgi", None)

    if app is None:
        return

    monitor = app.extensions.get("session_monitor")

    if monitor is not None:
        monitor.stop()

        worker.log.info("Vault session monitor stopped.")
