from __future__ import annotations

import logging
import os
from pathlib import Path

LOG_FILE = Path(os.getenv("EV3_LOG_FILE", str(Path(__file__).parent.parent.parent / "ev3_agent.log")))

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
_logger = logging.getLogger("ev3.trace")


def log_input(trace_id: str, message: str) -> None:
    _logger.info("TraceID=%s | INPUT | %s", trace_id, message[:200])


def log_output(trace_id: str, answer: str) -> None:
    _logger.info("TraceID=%s | OUTPUT | %s", trace_id, answer[:200])


def log_error(trace_id: str, error: str) -> None:
    _logger.error("TraceID=%s | ERROR | %s", trace_id, error[:200])


def log_blocked(trace_id: str, reason: str) -> None:
    _logger.warning("TraceID=%s | BLOCKED | %s", trace_id, reason)


def parse_log_file() -> list[dict]:
    if not LOG_FILE.exists():
        return []

    entries = []
    for line in LOG_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split(" | ", maxsplit=3)
        if len(parts) < 3:
            continue
        entries.append(
            {
                "timestamp": parts[0].strip(),
                "trace_id": _extract_trace_id(parts[1]),
                "event": parts[2].strip() if len(parts) > 2 else "",
                "message": parts[3].strip() if len(parts) > 3 else "",
            }
        )
    return entries


def analyze_logs() -> dict:
    entries = parse_log_file()
    trace_ids: dict[str, list[str]] = {}

    for entry in entries:
        tid = entry["trace_id"]
        if tid:
            trace_ids.setdefault(tid, []).append(entry["event"])

    incomplete = [
        tid
        for tid, events in trace_ids.items()
        if "INPUT" in events and "OUTPUT" not in events and "ERROR" not in events
    ]

    return {
        "total_entries": len(entries),
        "total_inputs": sum(1 for e in entries if e["event"] == "INPUT"),
        "total_outputs": sum(1 for e in entries if e["event"] == "OUTPUT"),
        "total_errors": sum(1 for e in entries if e["event"] == "ERROR"),
        "total_blocked": sum(1 for e in entries if e["event"] == "BLOCKED"),
        "unique_traces": len(trace_ids),
        "incomplete_traces": len(incomplete),
        "incomplete_trace_ids": incomplete[:20],
    }


def get_raw_logs(max_lines: int = 200) -> str:
    if not LOG_FILE.exists():
        return ""
    lines = LOG_FILE.read_text(encoding="utf-8", errors="ignore").splitlines()
    return "\n".join(lines[-max_lines:])


def clear_logs() -> None:
    if LOG_FILE.exists():
        LOG_FILE.write_text("", encoding="utf-8")


def _extract_trace_id(segment: str) -> str:
    segment = segment.strip()
    if segment.startswith("TraceID="):
        return segment.replace("TraceID=", "").strip()
    return ""