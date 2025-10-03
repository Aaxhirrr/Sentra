from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class ScaleMetrics:
    started_at: datetime
    rate_per_second: float
    events_processed: int
    simulated_latency_ms: float
    consumer_lag: float


class ScaleHarness:
    def __init__(self) -> None:
        self._started_at: datetime | None = None
        self._rate: float = 0.0

    def start(self, rate_per_second: float) -> ScaleMetrics:
        self._rate = max(rate_per_second, 1.0)
        self._started_at = datetime.now(timezone.utc)
        return self.current()

    def stop(self) -> None:
        self._started_at = None
        self._rate = 0.0

    def current(self) -> ScaleMetrics:
        if not self._started_at:
            return ScaleMetrics(
                started_at=datetime.now(timezone.utc),
                rate_per_second=0.0,
                events_processed=0,
                simulated_latency_ms=0.0,
                consumer_lag=0.0,
            )
        elapsed = (datetime.now(timezone.utc) - self._started_at).total_seconds()
        events_processed = int(self._rate * elapsed)
        # simplistic latency/lag model
        latency = max(30.0, round(1000 / self._rate, 2))
        consumer_lag = max(0.0, (self._rate * 0.1) - 5)
        return ScaleMetrics(
            started_at=self._started_at,
            rate_per_second=self._rate,
            events_processed=events_processed,
            simulated_latency_ms=latency,
            consumer_lag=round(consumer_lag, 2),
        )


scale_harness = ScaleHarness()
