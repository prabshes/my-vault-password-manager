from web.rate_limiter import AuthenticationRateLimiter


def test_rate_limiter_starts_unblocked():
    limiter = AuthenticationRateLimiter()

    assert limiter.failed_attempts == 0
    assert limiter.retry_after() == 0


def test_rate_limiter_allows_four_failed_attempts():
    limiter = AuthenticationRateLimiter()

    for _ in range(4):
        limiter.record_failure()

    assert limiter.failed_attempts == 4
    assert limiter.retry_after() == 0


def test_rate_limiter_blocks_after_five_failures(monkeypatch):
    monkeypatch.setattr(
        "web.rate_limiter.monotonic",
        lambda: 100.0,
    )

    limiter = AuthenticationRateLimiter()

    for _ in range(5):
        limiter.record_failure()

    assert limiter.failed_attempts == 5
    assert limiter.retry_after() == 60


def test_rate_limiter_expires_after_lockout(monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        "web.rate_limiter.monotonic",
        lambda: clock[0],
    )

    limiter = AuthenticationRateLimiter()

    for _ in range(5):
        limiter.record_failure()

    clock[0] = 130.0

    assert limiter.retry_after() == 30

    clock[0] = 160.0

    assert limiter.retry_after() == 0
    assert limiter.failed_attempts == 0


def test_rate_limiter_reset_clears_failures():
    limiter = AuthenticationRateLimiter()

    for _ in range(3):
        limiter.record_failure()

    limiter.reset()

    assert limiter.failed_attempts == 0
    assert limiter.retry_after() == 0


def test_blocked_attempts_do_not_extend_lockout(monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        "web.rate_limiter.monotonic",
        lambda: clock[0],
    )

    limiter = AuthenticationRateLimiter()

    for _ in range(5):
        limiter.record_failure()

    original_deadline = limiter.blocked_until

    clock[0] = 120.0

    limiter.record_failure()

    assert limiter.blocked_until == original_deadline
    assert limiter.failed_attempts == 5
    assert limiter.retry_after() == 40
