"""
ZNIE Structured Logging v22.1
JSON-formatted, UTC-timestamped logging for all ZNIE subsystems.
"""

import logging
import json
from datetime import datetime, timezone
from typing import Any, Dict


class ZNIEFormatter(logging.Formatter):
    """Emit log records as compact JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "module": record.name,
            "msg": record.getMessage(),
        }
        # Attach any extra structured fields passed via `extra=`
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            log_data.update(record.extra)
        # Also surface directly attached attributes (e.g. logger.info("x", extra={"k": v}))
        for key, value in record.__dict__.items():
            if key not in (
                "name", "msg", "args", "levelname", "levelno", "pathname",
                "filename", "module", "exc_info", "exc_text", "stack_info",
                "lineno", "funcName", "created", "msecs", "relativeCreated",
                "thread", "threadName", "processName", "process", "message",
                "taskName", "extra",
            ) and not key.startswith("_"):
                log_data[key] = value
        try:
            return json.dumps(log_data, default=str)
        except Exception:
            return json.dumps({"ts": log_data["ts"], "level": "ERROR",
                               "module": log_data["module"],
                               "msg": "Log serialisation failed"})


def get_logger(name: str) -> logging.Logger:
    """
    Return a logger scoped to the znie namespace.

    Handlers are only attached once; subsequent calls return the same logger.
    """
    logger = logging.getLogger(f"znie.{name}")
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(ZNIEFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
    return logger
