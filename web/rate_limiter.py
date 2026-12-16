from math import ceil
from time import monotonic


class AuthenticationRateLimiter:
    """Limit repeated failed master password attempts."""

    def __init__(
        self,
        max_attempts: int = 5,
        lockout_seconds: int = 60,
    ):
        self.max_attempts = max_attempts
        self.lockout_seconds = lockout_seconds

        self.failed_attempts = 0
        self.blocked_until = 0.0

    def retry_after(self) -> int:
        """Return the remaining lockout duration in seconds."""

        now = monotonic()

        if self.blocked_until == 0:
            return 0

        if now >= self.blocked_until:
            self.reset()
            return 0

        return ceil(self.blocked_until - now)

    def record_failure(self) -> None:
        """Record an unsuccessful authentication attempt."""

        if self.retry_after() > 0:
            return

        self.failed_attempts += 1

        if self.failed_attempts >= self.max_attempts:
            self.blocked_until = monotonic() + self.lockout_seconds

    def reset(self) -> None:
        """Clear failed attempts and temporary lockout."""

        self.failed_attempts = 0
        self.blocked_until = 0.0
