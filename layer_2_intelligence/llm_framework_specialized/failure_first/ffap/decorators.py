"""
Pattern Enforcement Decorators
Prevents forbidden anti-patterns at runtime.
"""

import time
import functools
from typing import Callable, Optional, Any
from datetime import datetime, timedelta

from .exceptions import ForbiddenPatternError, AxiomViolation


def forbid_silent_catch(func: Callable) -> Callable:
    """
    Prevents catch_and_ignore anti-pattern.
    Any exception must be logged or re-raised.
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            # If we catch here, it means the function didn't handle it properly
            raise ForbiddenPatternError(
                pattern_name="catch_and_ignore",
                location=f"{func.__module__}.{func.__name__}",
                context={"exception": str(e), "exception_type": type(e).__name__},
            )

    return wrapper


def retry_with_backoff(
    max_attempts: int = 3,
    initial_delay: float = 0.1,
    backoff_multiplier: float = 2.0,
    max_delay: float = 10.0,
    jitter: bool = True,
):
    """
    Decorator implementing correct retry pattern with exponential backoff.
    Prevents retry_without_backoff and retry_without_limit anti-patterns.

    Args:
        max_attempts: Maximum number of retry attempts
        initial_delay: Initial delay between retries (seconds)
        backoff_multiplier: Multiplier for exponential backoff
        max_delay: Maximum delay between retries (seconds)
        jitter: Add random jitter to prevent thundering herd
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            import random

            attempt = 0
            last_exception = None

            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempt += 1
                    last_exception = e

                    if attempt >= max_attempts:
                        # Max attempts reached - raise the last exception
                        raise

                    # Calculate delay with exponential backoff
                    delay = min(initial_delay * (backoff_multiplier ** (attempt - 1)), max_delay)

                    # Add jitter if enabled
                    if jitter:
                        delay = delay * (0.5 + random.random())

                    time.sleep(delay)

            # Should never reach here, but just in case
            raise last_exception

        return wrapper

    return decorator


def circuit_breaker(
    failure_threshold: int = 5, recovery_timeout: int = 60, expected_exception: type = Exception
):
    """
    Circuit breaker pattern to prevent cascading failures.
    Prevents retry_without_limit anti-pattern.

    Args:
        failure_threshold: Number of failures before opening circuit
        recovery_timeout: Seconds before attempting to close circuit
        expected_exception: Exception type that triggers circuit breaker
    """

    def decorator(func: Callable) -> Callable:
        state = {"failures": 0, "opened_at": None, "is_open": False}

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Check if circuit is open
            if state["is_open"]:
                # Check if recovery timeout has passed
                if datetime.utcnow() - state["opened_at"] > timedelta(seconds=recovery_timeout):
                    # Attempt to close circuit (half-open state)
                    state["is_open"] = False
                    state["failures"] = 0
                else:
                    raise ForbiddenPatternError(
                        pattern_name="circuit_open",
                        location=f"{func.__module__}.{func.__name__}",
                        context={
                            "failures": state["failures"],
                            "opened_at": state["opened_at"].isoformat(),
                            "recovery_timeout": recovery_timeout,
                        },
                    )

            try:
                result = func(*args, **kwargs)
                # Success - reset failure count
                state["failures"] = 0
                return result
            except expected_exception as e:
                state["failures"] += 1

                if state["failures"] >= failure_threshold:
                    # Open circuit
                    state["is_open"] = True
                    state["opened_at"] = datetime.utcnow()

                raise

        return wrapper

    return decorator


def require_context_on_escalation(func: Callable) -> Callable:
    """
    Enforces that escalation includes diagnostic context.
    Prevents alert_without_diagnosis anti-pattern.
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Check if context parameter is provided
        if "context" not in kwargs or not kwargs["context"]:
            raise ForbiddenPatternError(
                pattern_name="escalate_without_context",
                location=f"{func.__module__}.{func.__name__}",
                context={"message": "Escalation must include diagnostic context"},
            )

        required_fields = ["failure_mode", "component_state", "attempted_recoveries"]
        context = kwargs["context"]

        missing_fields = [field for field in required_fields if field not in context]

        if missing_fields:
            raise ForbiddenPatternError(
                pattern_name="escalate_without_context",
                location=f"{func.__module__}.{func.__name__}",
                context={"missing_fields": missing_fields, "required_fields": required_fields},
            )

        return func(*args, **kwargs)

    return wrapper


def audit_state_mutation(func: Callable) -> Callable:
    """
    Ensures state mutations are logged to audit trail.
    Prevents recover_without_audit_log anti-pattern.
    """

    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        import logging

        logger = logging.getLogger(f"ffap.audit.{self.__class__.__name__}")

        # Capture pre-state
        pre_state = getattr(self, "_capture_state", lambda: {})()

        # Execute mutation
        result = func(self, *args, **kwargs)

        # Capture post-state
        post_state = getattr(self, "_capture_state", lambda: {})()

        # Log to audit trail
        logger.info(
            f"State mutation: {func.__name__}",
            extra={
                "component": getattr(self, "component_name", "unknown"),
                "function": func.__name__,
                "timestamp": datetime.utcnow().isoformat(),
                "pre_state": pre_state,
                "post_state": post_state,
                "args": str(args),
                "kwargs": str(kwargs),
            },
        )

        return result

    return wrapper


def prevent_mutation_on_unknown(func: Callable) -> Callable:
    """
    Prevents state mutation when failure cause is unknown.
    Enforces axiom: state_integrity_over_availability.
    """

    @functools.wraps(func)
    def wrapper(self, failure_mode: Optional[str] = None, *args, **kwargs):
        if not failure_mode or failure_mode == "unknown":
            raise AxiomViolation(
                axiom_name="state_integrity_over_availability",
                violation_details="Cannot mutate state with unknown failure mode",
                context={"function": func.__name__, "component": getattr(self, "component_name", "unknown")},
            )

        return func(self, failure_mode, *args, **kwargs)

    return wrapper


def timeout(seconds: int):
    """
    Enforces timeout on operations.
    Prevents operations from running indefinitely.
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            import signal

            def timeout_handler(signum, frame):
                raise TimeoutError(f"Operation {func.__name__} exceeded timeout of {seconds}s")

            # Set the signal handler
            old_handler = signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(seconds)

            try:
                result = func(*args, **kwargs)
            finally:
                # Restore the old handler
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old_handler)

            return result

        return wrapper

    return decorator
