"""
Webhook Alert Dispatcher
========================

Broadcasts real-time alert payloads to registered HTTP webhook endpoints
whenever a GodTier analysis crosses a severity threshold.

Alert triggers:
  - integrity_band in {"High", "Critical"}
  - escalation_risk == True
  - total_issues_found >= ALERT_ISSUE_THRESHOLD (default: 5)

Webhook endpoints are stored in a lightweight SQLite table
(webhook_endpoints) inside veritaxis.db.

Env vars:
  WEBHOOK_ALERT_THRESHOLD_ISSUES   int — min issue count to alert (default: 5)
  WEBHOOK_RETRY_ATTEMPTS           int — HTTP retry attempts per endpoint (default: 3)
  WEBHOOK_TIMEOUT_SECONDS          int — per-request timeout (default: 10)
  WEBHOOK_SECRET                   str — if set, HMAC-SHA256 X-Veritaxis-Signature header is added

Usage (async):
    dispatcher = WebhookDispatcher()
    await dispatcher.dispatch_if_triggered(analysis_payload, item_metadata)

Endpoint management (sync):
    dispatcher.register_endpoint("https://hooks.example.com/veritaxis", labels=["high-risk"])
    dispatcher.list_endpoints()
    dispatcher.remove_endpoint(endpoint_id)
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger("veritaxis.delivery.webhook")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

ALERT_ISSUE_THRESHOLD: int = int(os.getenv("WEBHOOK_ALERT_THRESHOLD_ISSUES", "5"))
RETRY_ATTEMPTS: int = int(os.getenv("WEBHOOK_RETRY_ATTEMPTS", "3"))
TIMEOUT_SECONDS: int = int(os.getenv("WEBHOOK_TIMEOUT_SECONDS", "10"))
WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET", "")

_ALERT_BANDS = {"High", "Critical"}

try:
    import httpx as _httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    logger.warning("[WebhookDispatcher] httpx not installed — webhook delivery disabled")

try:
    from backend.storage.database_adapter import DatabaseAdapter
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    logger.warning("[WebhookDispatcher] DatabaseAdapter unavailable — endpoints in-memory only")

# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

_CREATE_ENDPOINTS_TABLE = """
CREATE TABLE IF NOT EXISTS webhook_endpoints (
    endpoint_id  TEXT PRIMARY KEY,
    url          TEXT NOT NULL UNIQUE,
    labels       TEXT,          -- JSON list of label strings
    active       INTEGER NOT NULL DEFAULT 1,
    created_at   TEXT NOT NULL
)
"""

_CREATE_DELIVERY_LOG = """
CREATE TABLE IF NOT EXISTS webhook_delivery_log (
    log_id       TEXT PRIMARY KEY,
    endpoint_id  TEXT,
    alert_type   TEXT,
    status_code  INTEGER,
    success      INTEGER,
    attempt      INTEGER,
    delivered_at TEXT NOT NULL
)
"""


# ---------------------------------------------------------------------------
# Result type
# ---------------------------------------------------------------------------


@dataclass
class DispatchResult:
    triggered: bool
    alert_type: Optional[str] = None
    endpoints_notified: int = 0
    endpoints_failed: int = 0
    details: List[Dict[str, Any]] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------


class WebhookDispatcher:
    """
    Evaluates analysis results against alert thresholds and fans out to
    all registered webhook endpoints.

    Endpoints are persisted in SQLite and loaded on demand.
    Falls back to in-memory list when database is unavailable.
    """

    def __init__(self, db_path: str = "storage/veritaxis.db"):
        self._db: Optional[DatabaseAdapter] = None
        self._memory_endpoints: List[Dict[str, Any]] = []   # fallback

        if DB_AVAILABLE:
            try:
                self._db = DatabaseAdapter(db_path)
                self._ensure_schema()
                logger.info("[WebhookDispatcher] DB ready at %s", db_path)
            except Exception as exc:
                logger.warning("[WebhookDispatcher] DB init failed (in-memory): %s", exc)
                self._db = None

    # ------------------------------------------------------------------
    # Alert evaluation + dispatch
    # ------------------------------------------------------------------

    async def dispatch_if_triggered(
        self,
        analysis: Dict[str, Any],
        item_meta: Optional[Dict[str, Any]] = None,
    ) -> DispatchResult:
        """
        Check threshold conditions; if met, broadcast to all active endpoints.

        Args:
            analysis:  GodTierOrchestrator result dict.
            item_meta: Optional metadata from the source SensorItem.
        """
        alert_type = self._evaluate_trigger(analysis)
        if not alert_type:
            return DispatchResult(triggered=False)

        endpoints = self.list_endpoints(active_only=True)
        if not endpoints:
            logger.info("[WebhookDispatcher] trigger=%s but no active endpoints registered", alert_type)
            return DispatchResult(triggered=True, alert_type=alert_type)

        payload = self._build_payload(alert_type, analysis, item_meta or {})
        results = await self._fan_out(endpoints, payload, alert_type)

        notified = sum(1 for r in results if r["success"])
        failed = len(results) - notified
        logger.info(
            "[WebhookDispatcher] dispatched alert=%s ok=%d fail=%d",
            alert_type, notified, failed,
        )
        return DispatchResult(
            triggered=True,
            alert_type=alert_type,
            endpoints_notified=notified,
            endpoints_failed=failed,
            details=results,
        )

    # ------------------------------------------------------------------
    # Endpoint management
    # ------------------------------------------------------------------

    def register_endpoint(
        self,
        url: str,
        labels: Optional[List[str]] = None,
    ) -> str:
        """Register a new webhook endpoint. Returns the endpoint_id UUID."""
        endpoint_id = str(uuid.uuid4())
        labels_json = json.dumps(labels or [])
        created_at = datetime.now(timezone.utc).isoformat()

        if self._db:
            try:
                with self._db.get_connection() as conn:
                    conn.execute(
                        "INSERT OR REPLACE INTO webhook_endpoints "
                        "(endpoint_id, url, labels, active, created_at) VALUES (?, ?, ?, 1, ?)",
                        (endpoint_id, url, labels_json, created_at),
                    )
                logger.info("[WebhookDispatcher] registered endpoint %s → %s", endpoint_id, url)
                return endpoint_id
            except Exception as exc:
                logger.error("[WebhookDispatcher] register_endpoint DB error: %s", exc)

        # In-memory fallback
        self._memory_endpoints.append(
            {"endpoint_id": endpoint_id, "url": url, "labels": labels or [], "active": True}
        )
        return endpoint_id

    def list_endpoints(self, active_only: bool = False) -> List[Dict[str, Any]]:
        if self._db:
            try:
                with self._db.get_connection() as conn:
                    if active_only:
                        rows = conn.execute(
                            "SELECT * FROM webhook_endpoints WHERE active=1"
                        ).fetchall()
                    else:
                        rows = conn.execute("SELECT * FROM webhook_endpoints").fetchall()
                return [
                    {
                        **dict(r),
                        "labels": json.loads(r["labels"] or "[]"),
                    }
                    for r in rows
                ]
            except Exception as exc:
                logger.error("[WebhookDispatcher] list_endpoints error: %s", exc)

        if active_only:
            return [e for e in self._memory_endpoints if e.get("active")]
        return list(self._memory_endpoints)

    def remove_endpoint(self, endpoint_id: str) -> bool:
        if self._db:
            try:
                with self._db.get_connection() as conn:
                    conn.execute(
                        "UPDATE webhook_endpoints SET active=0 WHERE endpoint_id=?",
                        (endpoint_id,),
                    )
                return True
            except Exception as exc:
                logger.error("[WebhookDispatcher] remove_endpoint error: %s", exc)

        self._memory_endpoints = [
            e for e in self._memory_endpoints if e["endpoint_id"] != endpoint_id
        ]
        return True

    # ------------------------------------------------------------------
    # Internal — trigger evaluation
    # ------------------------------------------------------------------

    def _evaluate_trigger(self, analysis: Dict[str, Any]) -> Optional[str]:
        agg = analysis.get("aggregate_assessment", {})
        band = agg.get("integrity_band", "")
        escalation = agg.get("escalation_risk", False)
        issues = agg.get("total_issues_found", 0)

        if escalation:
            return "ESCALATION_RISK"
        if band in _ALERT_BANDS:
            return f"HIGH_INTEGRITY_VIOLATION:{band}"
        if issues >= ALERT_ISSUE_THRESHOLD:
            return f"ISSUE_THRESHOLD_EXCEEDED:{issues}"
        return None

    # ------------------------------------------------------------------
    # Internal — payload construction
    # ------------------------------------------------------------------

    @staticmethod
    def _build_payload(
        alert_type: str,
        analysis: Dict[str, Any],
        item_meta: Dict[str, Any],
    ) -> Dict[str, Any]:
        agg = analysis.get("aggregate_assessment", {})
        return {
            "veritaxis_alert": True,
            "alert_type": alert_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "item": {
                "title": item_meta.get("title", ""),
                "url": item_meta.get("url", ""),
                "source_name": item_meta.get("source_name", ""),
                "item_id": item_meta.get("item_id", ""),
            },
            "summary": {
                "integrity_band": agg.get("integrity_band"),
                "total_issues": agg.get("total_issues_found"),
                "confidence": agg.get("confidence"),
                "escalation_risk": agg.get("escalation_risk"),
            },
            "analysis_status": analysis.get("status"),
        }

    # ------------------------------------------------------------------
    # Internal — HTTP fan-out
    # ------------------------------------------------------------------

    async def _fan_out(
        self,
        endpoints: List[Dict[str, Any]],
        payload: Dict[str, Any],
        alert_type: str,
    ) -> List[Dict[str, Any]]:
        import asyncio

        tasks = [
            self._post_to_endpoint(ep, payload, alert_type)
            for ep in endpoints
        ]
        return list(await asyncio.gather(*tasks, return_exceptions=False))

    async def _post_to_endpoint(
        self,
        endpoint: Dict[str, Any],
        payload: Dict[str, Any],
        alert_type: str,
    ) -> Dict[str, Any]:
        if not HTTPX_AVAILABLE:
            return {
                "endpoint_id": endpoint["endpoint_id"],
                "url": endpoint["url"],
                "success": False,
                "error": "httpx not installed",
            }

        body = json.dumps(payload, default=str).encode()
        headers = {"Content-Type": "application/json"}

        if WEBHOOK_SECRET:
            sig = hmac.new(
                WEBHOOK_SECRET.encode(), body, hashlib.sha256
            ).hexdigest()
            headers["X-Veritaxis-Signature"] = f"sha256={sig}"

        url = endpoint["url"]
        last_error: Optional[str] = None
        status_code: Optional[int] = None

        for attempt in range(1, RETRY_ATTEMPTS + 1):
            try:
                async with _httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
                    resp = await client.post(url, content=body, headers=headers)
                    status_code = resp.status_code
                    if resp.is_success:
                        self._log_delivery(endpoint["endpoint_id"], alert_type, status_code, True, attempt)
                        return {
                            "endpoint_id": endpoint["endpoint_id"],
                            "url": url,
                            "success": True,
                            "status_code": status_code,
                            "attempt": attempt,
                        }
                    last_error = f"HTTP {status_code}"
                    logger.warning("[WebhookDispatcher] attempt %d/%d HTTP %d for %s", attempt, RETRY_ATTEMPTS, status_code, url)
            except Exception as exc:
                last_error = str(exc)
                logger.warning("[WebhookDispatcher] attempt %d/%d error for %s: %s", attempt, RETRY_ATTEMPTS, url, exc)

        self._log_delivery(endpoint["endpoint_id"], alert_type, status_code, False, RETRY_ATTEMPTS)
        return {
            "endpoint_id": endpoint["endpoint_id"],
            "url": url,
            "success": False,
            "status_code": status_code,
            "error": last_error,
        }

    # ------------------------------------------------------------------
    # Internal — delivery log
    # ------------------------------------------------------------------

    def _log_delivery(
        self,
        endpoint_id: str,
        alert_type: str,
        status_code: Optional[int],
        success: bool,
        attempt: int,
    ) -> None:
        if not self._db:
            return
        try:
            with self._db.get_connection() as conn:
                conn.execute(
                    "INSERT INTO webhook_delivery_log "
                    "(log_id, endpoint_id, alert_type, status_code, success, attempt, delivered_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        str(uuid.uuid4()),
                        endpoint_id,
                        alert_type,
                        status_code,
                        int(success),
                        attempt,
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )
        except Exception as exc:
            logger.error("[WebhookDispatcher] delivery log write failed: %s", exc)

    # ------------------------------------------------------------------
    # Internal — schema
    # ------------------------------------------------------------------

    def _ensure_schema(self) -> None:
        with self._db.get_connection() as conn:
            conn.execute(_CREATE_ENDPOINTS_TABLE)
            conn.execute(_CREATE_DELIVERY_LOG)
