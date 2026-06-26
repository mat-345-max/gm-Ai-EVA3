from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from typing import Deque


@dataclass
class CallRecord:
    trace_id: str
    intent: str
    duration_ms: float
    success: bool
    blocked: bool = False
    timestamp: float = field(default_factory=time.time)


class MetricsCollector:
    def __init__(self, max_history: int = 100) -> None:
        self._history: Deque[CallRecord] = deque(maxlen=max_history)
        self._active: dict[str, float] = {}

    def start_call(self, trace_id: str) -> None:
        self._active[trace_id] = time.perf_counter()

    def end_call(
        self,
        trace_id: str,
        intent: str,
        success: bool,
        blocked: bool = False,
    ) -> float:
        start = self._active.pop(trace_id, time.perf_counter())
        duration_ms = (time.perf_counter() - start) * 1000
        self._history.append(
            CallRecord(
                trace_id=trace_id,
                intent=intent,
                duration_ms=duration_ms,
                success=success,
                blocked=blocked,
            )
        )
        return duration_ms

    def record_error(self, trace_id: str, intent: str) -> None:
        duration_ms = self.end_call(trace_id, intent, success=False)
        return duration_ms

    def summary(self) -> dict:
        records = list(self._history)
        total = len(records)
        errors = sum(1 for r in records if not r.success)
        blocked = sum(1 for r in records if r.blocked)
        times = [r.duration_ms for r in records]
        avg_ms = sum(times) / len(times) if times else 0.0

        return {
            "total_requests": total,
            "total_errors": errors,
            "total_blocked": blocked,
            "avg_latency_ms": round(avg_ms, 2),
            "min_latency_ms": round(min(times), 2) if times else 0.0,
            "max_latency_ms": round(max(times), 2) if times else 0.0,
        }

    def call_history(self) -> list[dict]:
        return [
            {
                "trace_id": r.trace_id,
                "intent": r.intent,
                "duration_ms": round(r.duration_ms, 2),
                "success": r.success,
                "blocked": r.blocked,
                "timestamp": r.timestamp,
            }
            for r in reversed(self._history)
        ]


metrics_collector = MetricsCollector()