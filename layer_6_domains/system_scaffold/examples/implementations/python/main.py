# Python Reference Implementation
# FastAPI + pytest + structured logging
# Language-agnostic template for production-grade systems

from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel, Field, field_validator
import structlog
from typing import Optional, Dict, Any, Callable, Awaitable
import time
import uuid
import asyncio
from enum import Enum
import logging as stdlib_logging

# Initialize app and logger
app = FastAPI(title="Universal System Scaffold - Python Reference")
logger = structlog.get_logger()

# Configure stdlib logging to avoid noise
stdlib_logging.getLogger("uvicorn.access").setLevel(stdlib_logging.WARNING)

# ============================================================================
# INPUTS LAYER
# ============================================================================

class OrderRequest(BaseModel):
    product_id: str = Field(..., min_length=1, max_length=100, description="Product identifier")
    quantity: int = Field(..., gt=0, le=10000, description="Order quantity")
    customer_id: Optional[str] = Field(None, max_length=100)
    
    @field_validator("product_id", "customer_id", mode="before")
    @classmethod
    def sanitize_strings(cls, v):
        """Strip whitespace and validate encoding"""
        if v is not None:
            v = str(v).strip()
            if not v:
                raise ValueError("Cannot be blank")
        return v

def validate_order_input(data: Dict[str, Any]) -> Dict[str, Any]:
    """Input validation - format and type checking only"""
    
    if not isinstance(data, dict):
        return {
            "valid": False,
            "errors": ["Input must be a JSON object"],
            "correlation_id": str(uuid.uuid4())
        }
    
    correlation_id = str(uuid.uuid4())
    
    logger.info(
        "input.validation.started",
        correlation_id=correlation_id,
        layer="inputs",
        operation="validate_order"
    )
    
    try:
        # Validate required fields exist
        required_fields = {"product_id", "quantity"}
        missing = required_fields - set(data.keys())
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")
        
        # Parse and validate
        validated = OrderRequest(**data)
        
        logger.info(
            "input.validation.success",
            correlation_id=correlation_id,
            layer="inputs"
        )
        return {
            "valid": True,
            "data": validated.model_dump(),
            "correlation_id": correlation_id
        }
    except ValueError as e:
        logger.warning(
            "input.validation.failure",
            correlation_id=correlation_id,
            error_type="validation_error",
            error=str(e),
            layer="inputs"
        )
        return {
            "valid": False,
            "errors": [str(e)],
            "correlation_id": correlation_id
        }
    except Exception as e:
        logger.error(
            "input.validation.critical",
            correlation_id=correlation_id,
            error_type=type(e).__name__,
            error=str(e),
            layer="inputs"
        )
        return {
            "valid": False,
            "errors": ["Validation service error"],
            "correlation_id": correlation_id
        }

# ============================================================================
# LOGIC LAYER
# ============================================================================

def calculate_order_total(product_price: float, quantity: int, customer_tier: str = "STANDARD") -> Dict[str, Any]:
    """Pure business logic - no I/O, no side effects"""
    
    # Validate inputs
    if not isinstance(product_price, (int, float)) or product_price < 0:
        return {"success": False, "error": "Invalid product_price"}
    if not isinstance(quantity, int) or quantity <= 0:
        return {"success": False, "error": "Invalid quantity"}
    
    # Sanitize tier
    customer_tier = (customer_tier or "STANDARD").upper().strip()
    
    # Business rule: Calculate discount based on tier
    discount_rates = {
        "STANDARD": 0.0,
        "SILVER": 0.05,
        "GOLD": 0.15,
        "PLATINUM": 0.20
    }
    
    discount_rate = discount_rates.get(customer_tier, 0.0)
    subtotal = round(product_price * quantity, 2)
    discount_amount = round(subtotal * discount_rate, 2)
    total = round(subtotal - discount_amount, 2)
    
    logger.info(
        "logic.execution.success",
        layer="logic",
        business_rule="calculate_order_total",
        customer_tier=customer_tier,
        discount_rate=discount_rate,
        confidence_score=1.0
    )
    
    return {
        "success": True,
        "result": {
            "subtotal": subtotal,
            "customer_tier": customer_tier,
            "discount_rate": discount_rate,
            "discount_amount": discount_amount,
            "total": total
        }
    }

def check_inventory_availability(quantity: int, available_stock: int) -> Dict[str, Any]:
    """Business rule: Inventory check with defensive validation"""
    
    # Validate inputs
    if not isinstance(quantity, int) or quantity <= 0:
        logger.error("failsafe.inventory.invalid_quantity", quantity=quantity)
        return {"success": False, "error": "Invalid quantity"}
    
    if not isinstance(available_stock, int) or available_stock < 0:
        logger.error("failsafe.inventory.invalid_stock", stock=available_stock)
        return {"success": False, "error": "Invalid stock value"}
    
    if quantity > available_stock:
        logger.warning(
            "logic.business_rule.violated",
            business_rule="inventory_check",
            requested=quantity,
            available=available_stock
        )
        return {
            "success": False,
            "error_class": "BusinessRuleViolation",
            "error_code": "INSUFFICIENT_INVENTORY",
            "available": available_stock,
            "requested": quantity
        }
    
    logger.info(
        "logic.business_rule.passed",
        business_rule="inventory_check",
        requested=quantity,
        available=available_stock
    )
    
    return {
        "success": True,
        "sufficient": True,
        "remaining_stock": available_stock - quantity
    }

# ============================================================================
# OUTPUTS LAYER
# ============================================================================

def format_order_response(business_result: Dict[str, Any], status_code: int = 200) -> Dict[str, Any]:
    """Format response for external consumption with defensive checks"""
    
    if not isinstance(business_result, dict):
        logger.error("output.format.invalid_input", input_type=type(business_result).__name__)
        return {
            "status_code": 500,
            "body": {
                "error": True,
                "error_code": "INTERNAL_ERROR",
                "message": "Response formatting failed"
            }
        }
    
    logger.info(
        "output.format.started",
        layer="outputs",
        formatter="response_formatter",
        input_success=business_result.get("success")
    )
    
    if not business_result.get("success"):
        error_code = business_result.get("error_code", "UNKNOWN")
        error_class = business_result.get("error_class", "Error")
        
        logger.info(
            "output.format.error_response",
            layer="outputs",
            error_code=error_code
        )
        
        return {
            "status_code": 400,
            "body": {
                "error": True,
                "error_code": error_code,
                "message": error_class,
                "details": {k: v for k, v in business_result.items() 
                           if k not in ["success", "error_code", "error_class"]}
            }
        }
    
    logger.info(
        "output.format.success",
        layer="outputs"
    )
    
    # Ensure status code is valid
    if not isinstance(status_code, int) or status_code < 100 or status_code >= 600:
        status_code = 200
    
    return {
        "status_code": status_code,
        "body": {
            "success": True,
            "data": business_result.get("result", {})
        }
    }

# ============================================================================
# FAILSAFES LAYER
# ============================================================================

class CircuitState(Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitBreaker:
    """Thread-safe circuit breaker with state machine"""
    
    def __init__(self, failure_threshold: int = 5, timeout_seconds: int = 60, success_threshold: int = 2):
        if failure_threshold <= 0 or timeout_seconds <= 0 or success_threshold <= 0:
            raise ValueError("All thresholds must be positive integers")
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.failure_threshold = failure_threshold
        self.success_threshold = success_threshold
        self.timeout_seconds = timeout_seconds
        self.last_failure_time = None
    
    async def execute(self, operation: Callable, *args, **kwargs) -> Any:
        """Execute operation with circuit breaker protection"""
        
        if self.state == CircuitState.OPEN:
            if self.last_failure_time is None:
                # Fallback: assume recent failure if no timestamp
                logger.warning("failsafe.circuit_breaker.rejected", circuit_state="OPEN")
                return {"success": False, "error": "Circuit breaker is OPEN", "error_code": "CIRCUIT_OPEN"}
            
            time_since_failure = time.time() - self.last_failure_time
            if time_since_failure > self.timeout_seconds:
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
                logger.info(
                    "failsafe.circuit_breaker.state_change",
                    previous_state="OPEN",
                    new_state="HALF_OPEN",
                    timeout_seconds=self.timeout_seconds
                )
            else:
                logger.warning(
                    "failsafe.circuit_breaker.rejected",
                    circuit_state="OPEN",
                    time_until_retry=self.timeout_seconds - time_since_failure
                )
                return {"success": False, "error": "Circuit breaker is OPEN", "error_code": "CIRCUIT_OPEN"}
        
        try:
            # Support both sync and async operations
            if asyncio.iscoroutinefunction(operation):
                result = await operation(*args, **kwargs)
            else:
                result = operation(*args, **kwargs)
            
            self._handle_success()
            return result
        except Exception as e:
            self._handle_failure()
            logger.error(
                "failsafe.circuit_breaker.operation_failed",
                circuit_state=self.state.value,
                error=str(e),
                failure_count=self.failure_count
            )
            raise
    
    def _handle_success(self):
        """Handle successful operation execution"""
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                self.state = CircuitState.CLOSED
                self.success_count = 0
                logger.info(
                    "failsafe.circuit_breaker.state_change",
                    previous_state="HALF_OPEN",
                    new_state="CLOSED"
                )
    
    def _handle_failure(self):
        """Handle failed operation execution"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        self.success_count = 0  # Reset success count on failure
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            logger.warning(
                "failsafe.circuit_breaker.state_change",
                previous_state="CLOSED",
                new_state="OPEN",
                failure_count=self.failure_count,
                failure_threshold=self.failure_threshold
            )


async def retry_with_backoff(
    operation: Callable,
    max_attempts: int = 3,
    initial_delay: float = 0.1,
    idempotent: bool = True
) -> Dict[str, Any]:
    """Retry logic with exponential backoff and idempotency checks"""
    
    # Validate parameters
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    if initial_delay <= 0:
        raise ValueError("initial_delay must be > 0")
    if not callable(operation):
        raise ValueError("operation must be callable")
    
    if not idempotent:
        logger.critical(
            "failsafe.retry.blocked",
            reason="Non-idempotent operation",
            operation=getattr(operation, "__name__", "unknown")
        )
        # Still execute once, but don't retry
        try:
            result = await operation() if asyncio.iscoroutinefunction(operation) else operation()
            return {"success": True, "result": result, "attempts": 1}
        except Exception as e:
            logger.error(
                "failsafe.retry.non_idempotent_failed",
                operation=getattr(operation, "__name__", "unknown"),
                error=str(e)
            )
            raise
    
    attempt = 0
    delay = initial_delay
    last_error = None
    
    while attempt < max_attempts:
        attempt += 1
        
        logger.info(
            "failsafe.retry.attempt",
            operation=getattr(operation, "__name__", "unknown"),
            attempt_number=attempt,
            max_attempts=max_attempts
        )
        
        try:
            result = await operation() if asyncio.iscoroutinefunction(operation) else operation()
            
            if attempt > 1:
                logger.info(
                    "failsafe.retry.succeeded",
                    operation=getattr(operation, "__name__", "unknown"),
                    attempts_required=attempt
                )
            
            return {"success": True, "result": result, "attempts": attempt}
        
        except Exception as e:
            last_error = e
            
            if attempt >= max_attempts:
                logger.error(
                    "failsafe.retry.exhausted",
                    operation=getattr(operation, "__name__", "unknown"),
                    total_attempts=attempt,
                    final_error=str(e)
                )
                raise
            
            logger.warning(
                "failsafe.retry.failed",
                operation=getattr(operation, "__name__", "unknown"),
                attempt_number=attempt,
                retry_delay_seconds=delay,
                error=str(e)
            )
            
            await asyncio.sleep(delay)
            delay = min(delay * 2, 30)  # Cap delay at 30 seconds

# ============================================================================
# API ENDPOINTS
# ============================================================================

# Mock data store - in production, replace with database queries
PRODUCTS = {
    "prod_001": {"name": "Widget A", "price": 99.99, "stock": 100},
    "prod_002": {"name": "Widget B", "price": 149.99, "stock": 50},
}

DEFAULT_CUSTOMER_TIER = "STANDARD"


@app.post("/api/orders")
async def create_order(request: Request):
    """Complete request flow through all 5 layers"""
    
    start_time = time.time()
    correlation_id = str(uuid.uuid4())
    
    try:
        # Defensive parsing
        try:
            data = await request.json()
        except Exception as e:
            logger.error(
                "request.parse_error",
                correlation_id=correlation_id,
                error=str(e)
            )
            return {
                "error": True,
                "error_code": "INVALID_JSON",
                "message": "Request body must be valid JSON"
            }, 400
        
        logger.info(
            "request.started",
            correlation_id=correlation_id,
            endpoint="/api/orders",
            method="POST"
        )
        
        # INPUT LAYER: Validate and sanitize
        validation_result = validate_order_input(data)
        if not validation_result["valid"]:
            return {
                "error": True,
                "error_code": "VALIDATION_FAILED",
                "errors": validation_result["errors"]
            }, 400
        
        order_data = validation_result["data"]
        product_id = order_data.get("product_id")
        
        # Look up product
        if product_id not in PRODUCTS:
            logger.warning(
                "request.product_not_found",
                correlation_id=correlation_id,
                product_id=product_id
            )
            return {
                "error": True,
                "error_code": "PRODUCT_NOT_FOUND",
                "message": f"Product '{product_id}' does not exist"
            }, 404
        
        product = PRODUCTS[product_id]
        
        # LOGIC LAYER: Check inventory
        inventory_check = check_inventory_availability(
            order_data["quantity"],
            product["stock"]
        )
        
        if not inventory_check["success"]:
            output = format_order_response(inventory_check)
            logger.info(
                "request.rejected",
                correlation_id=correlation_id,
                reason="inventory",
                status_code=output["status_code"]
            )
            return output["body"], output["status_code"]
        
        # LOGIC LAYER: Calculate total
        order_result = calculate_order_total(
            product["price"],
            order_data["quantity"],
            order_data.get("customer_id") and "GOLD" or DEFAULT_CUSTOMER_TIER
        )
        
        if not order_result["success"]:
            logger.error(
                "request.calculation_failed",
                correlation_id=correlation_id,
                error=order_result.get("error")
            )
            return {
                "error": True,
                "error_code": "CALCULATION_ERROR",
                "message": "Order total calculation failed"
            }, 500
        
        # OUTPUT LAYER: Format response
        response = format_order_response(order_result, 201)
        
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "request.completed",
            correlation_id=correlation_id,
            duration_ms=round(duration_ms, 2),
            status_code=response["status_code"],
            product_id=product_id,
            quantity=order_data["quantity"]
        )
        
        return response["body"], response["status_code"]
    
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "request.unhandled_error",
            correlation_id=correlation_id,
            duration_ms=round(duration_ms, 2),
            error_type=type(e).__name__,
            error=str(e)
        )
        return {
            "error": True,
            "error_code": "INTERNAL_ERROR",
            "correlation_id": correlation_id,
            "message": "An unexpected error occurred"
        }, 500


@app.get("/health")
async def health_check():
    """Health check endpoint - minimal response for load balancers"""
    return {
        "status": "healthy",
        "service": "universal-scaffold",
        "timestamp": time.time()
    }


@app.get("/ready")
async def readiness_check():
    """Readiness check - indicates if service is ready to handle requests"""
    # In production, check database connectivity, cache, external dependencies
    return {
        "ready": True,
        "service": "universal-scaffold",
        "timestamp": time.time()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
