from __future__ import annotations

from fastapi import APIRouter

from app.observability.metrics import metrics_collector
from app.observability.security import blocked_stats
from app.observability.traceability import analyze_logs, clear_logs, get_raw_logs
from app.models.agent_models import AgentRequest
from app.services.agent_service import agent_service

router = APIRouter(prefix="/observability", tags=["observability"])


@router.get("/metrics")
async def get_metrics() -> dict:
    return {
        "summary": metrics_collector.summary(),
        "call_history": metrics_collector.call_history(),
    }


@router.get("/logs/analysis")
async def get_log_analysis() -> dict:
    return analyze_logs()


@router.get("/logs/raw")
async def get_raw_log() -> dict:
    return {"content": get_raw_logs()}


@router.delete("/logs")
async def delete_logs() -> dict:
    clear_logs()
    return {"ok": True}


@router.get("/security/stats")
async def get_security_stats() -> dict:
    return blocked_stats()


@router.post("/test-run")
async def run_test(payload: dict) -> dict:
    session_id = str(payload.get("session_id", "ev3-test"))
    user_message = str(payload.get("user_message", ""))
    expected_keywords: list[str] = payload.get("expected_keywords", [])
    metadata: dict = payload.get("metadata", {})

    request = AgentRequest(
        session_id=session_id,
        user_message=user_message,
        debug=True,
        metadata=metadata,
    )

    response = await agent_service.process(request)

    answer_lower = response.answer.lower()
    matched = [kw for kw in expected_keywords if kw.lower() in answer_lower]
    precision = len(matched) / len(expected_keywords) if expected_keywords else 1.0

    return {
        "trace_id": response.trace_id,
        "answer": response.answer,
        "success": response.success,
        "blocked": response.blocked,
        "block_reason": response.block_reason,
        "duration_ms": response.duration_ms,
        "precision": round(precision, 3),
        "matched_keywords": matched,
        "missing_keywords": [kw for kw in expected_keywords if kw not in matched],
    }


@router.post("/test-batch")
async def run_batch(payload: dict) -> dict:
    test_cases: list[dict] = payload.get("test_cases", [])
    results = []

    for case in test_cases:
        result = await run_test(case)
        results.append({
            "label": case.get("label", "sin nombre"),
            **result,
        })

    total = len(results)
    avg_precision = sum(r["precision"] for r in results) / total if total else 0
    avg_latency = sum(r["duration_ms"] for r in results) / total if total else 0
    errors = sum(1 for r in results if not r["success"])
    blocked_count = sum(1 for r in results if r["blocked"])

    return {
        "results": results,
        "summary": {
            "total": total,
            "avg_precision": round(avg_precision, 3),
            "avg_latency_ms": round(avg_latency, 2),
            "errors": errors,
            "blocked": blocked_count,
        },
    }