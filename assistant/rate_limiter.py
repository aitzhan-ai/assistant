"""Token bucket rate limiter utilities."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class TokenBucket:
    """Simple token bucket implementation.

    `refill_rate` is measured in tokens per second.
    """

    capacity: float
    refill_rate: float
    tokens: float
    last_refill_ts: float

    def refill(self, now_ts: float) -> None:
        """Refill tokens based on elapsed time.

        Guards against non-monotonic clocks: if `now_ts` is earlier than
        `last_refill_ts` we treat elapsed time as 0 so tokens never decrease or
        grow unexpectedly.
        """

        elapsed = max(0.0, now_ts - self.last_refill_ts)
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
        self.last_refill_ts = max(self.last_refill_ts, now_ts)

    def try_consume(self, amount: float, now_ts: float) -> bool:
        """Attempt to consume `amount` tokens."""

        if amount <= 0:
            raise ValueError("amount must be positive")

        self.refill(now_ts)
        if self.tokens < amount:
            return False

        self.tokens -= amount
        return True
