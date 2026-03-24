"""
Tests for Universal System Scaffold - Python Reference Implementation
Run with: pytest test_main.py -v
"""

import pytest
from main import (
    validate_order_input,
    calculate_order_total,
    check_inventory_availability,
    format_order_response,
    CircuitBreaker,
    retry_with_backoff
)

# ============================================================================
# INPUT LAYER TESTS
# ============================================================================

def test_valid_input_passes():
    """TEST-INPUT-001: Happy path - valid input"""
    data = {
        "product_id": "prod_001",
        "quantity": 5,
        "customer_id": "cust_123"
    }
    
    result = validate_order_input(data)
    
    assert result["valid"] == True
    assert result["data"]["product_id"] == "prod_001"
    assert result["data"]["quantity"] == 5

def test_missing_required_field_fails():
    """TEST-INPUT-004: Failure - missing required field"""
    data = {"product_id": "prod_001"}  # missing quantity
    
    result = validate_order_input(data)
    
    assert result["valid"] == False
    assert len(result["errors"]) > 0

def test_invalid_quantity_fails():
    """TEST-INPUT-006: Failure - out of range value"""
    data = {"product_id": "prod_001", "quantity": -5}
    
    result = validate_order_input(data)
    
    assert result["valid"] == False

# ============================================================================
# LOGIC LAYER TESTS
# ============================================================================

def test_discount_calculation_standard():
    """TEST-LOGIC-001: Happy path - simple decision"""
    result = calculate_order_total(100.0, 2, "STANDARD")
    
    assert result["success"] == True
    assert result["result"]["subtotal"] == 200.0
    assert result["result"]["discount_rate"] == 0.0
    assert result["result"]["total"] == 200.0

def test_discount_calculation_gold():
    """TEST-LOGIC-002: Happy path - complex decision"""
    result = calculate_order_total(100.0, 10, "GOLD")
    
    assert result["success"] == True
    assert result["result"]["subtotal"] == 1000.0
    assert result["result"]["discount_rate"] == 0.15
    assert result["result"]["discount_amount"] == 150.0
    assert result["result"]["total"] == 850.0

def test_insufficient_inventory_prevents_order():
    """TEST-LOGIC-005: Failure - business rule violation"""
    result = check_inventory_availability(100, 50)
    
    assert result["success"] == False
    assert result["error_class"] == "BusinessRuleViolation"
    assert result["error_code"] == "INSUFFICIENT_INVENTORY"

def test_sufficient_inventory_allows_order():
    """TEST-LOGIC-001: Happy path - inventory check"""
    result = check_inventory_availability(30, 50)
    
    assert result["success"] == True
    assert result["sufficient"] == True

# ============================================================================
# OUTPUT LAYER TESTS
# ============================================================================

def test_format_success_response():
    """TEST-OUTPUT-001: Happy path - JSON serialization"""
    business_result = {
        "success": True,
        "result": {"total": 850.0, "discount": 150.0}
    }
    
    output = format_order_response(business_result, 201)
    
    assert output["status_code"] == 201
    assert output["body"]["success"] == True
    assert "data" in output["body"]

def test_format_error_response():
    """TEST-OUTPUT-002: Happy path - error response format"""
    business_result = {
        "success": False,
        "error_class": "ValidationError",
        "error_code": "INVALID_INPUT"
    }
    
    output = format_order_response(business_result)
    
    assert output["status_code"] == 400
    assert output["body"]["error"] == True
    assert output["body"]["error_code"] == "INVALID_INPUT"

# ============================================================================
# FAILSAFE TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_retry_succeeds_on_third_attempt():
    """TEST-RETRY-002: Happy path - success after retry"""
    call_count = 0
    
    def flaky_operation():
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise Exception("Temporary failure")
        return "success"
    
    result = await retry_with_backoff(flaky_operation, max_attempts=3)
    
    assert result["success"] == True
    assert result["attempts"] == 3

@pytest.mark.asyncio
async def test_retry_exhausted_raises():
    """TEST-RETRY-004: Failure - max retries exhausted"""
    def always_fails():
        raise Exception("Permanent failure")
    
    with pytest.raises(Exception):
        await retry_with_backoff(always_fails, max_attempts=3)

@pytest.mark.asyncio
async def test_non_idempotent_no_retry():
    """TEST-RETRY-008: Critical - non-idempotent blocked"""
    call_count = 0
    
    def payment_operation():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            raise Exception("Payment timeout")
        return "success"
    
    with pytest.raises(Exception):
        # Should not retry - fails on first attempt
        await retry_with_backoff(payment_operation, max_attempts=3, idempotent=False)
    
    assert call_count == 1  # Called only once

@pytest.mark.asyncio
async def test_circuit_breaker_opens_after_threshold():
    """TEST-CB-002: Failure - opens after threshold"""
    circuit = CircuitBreaker(failure_threshold=3)
    
    async def failing_operation():
        raise Exception("Service down")
    
    # Trigger failures
    for _ in range(3):
        try:
            await circuit.execute(failing_operation)
        except:
            pass
    
    assert circuit.state.value == "OPEN"

@pytest.mark.asyncio
async def test_circuit_breaker_allows_when_closed():
    """TEST-CB-001: Happy path - closed state allows"""
    circuit = CircuitBreaker()
    
    async def successful_operation():
        return "success"
    
    result = await circuit.execute(successful_operation)
    assert result == "success"
    assert circuit.state.value == "CLOSED"

# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_end_to_end_valid_order():
    """TEST-INTEG-001: Complete request flow"""
    # Input validation
    validation = validate_order_input({
        "product_id": "prod_001",
        "quantity": 5
    })
    assert validation["valid"] == True
    
    # Inventory check
    inventory = check_inventory_availability(5, 100)
    assert inventory["success"] == True
    
    # Calculate total
    order = calculate_order_total(99.99, 5, "GOLD")
    assert order["success"] == True
    
    # Format output
    output = format_order_response(order, 201)
    assert output["status_code"] == 201

def test_end_to_end_insufficient_inventory():
    """TEST-INTEG-002: Invalid input rejected early"""
    # Input validation passes
    validation = validate_order_input({
        "product_id": "prod_001",
        "quantity": 200
    })
    assert validation["valid"] == True
    
    # Inventory check fails
    inventory = check_inventory_availability(200, 50)
    assert inventory["success"] == False
    
    # Error response formatted
    output = format_order_response(inventory)
    assert output["status_code"] == 400
