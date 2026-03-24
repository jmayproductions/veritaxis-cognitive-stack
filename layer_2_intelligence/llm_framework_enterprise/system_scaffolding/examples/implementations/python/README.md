# Python Reference Implementation

Working FastAPI application demonstrating the Universal System Scaffold.

## Setup

```bash
cd examples/implementations/python
pip install -r requirements.txt
```

## Run

```bash
python main.py
# Server starts on http://localhost:8000
```

## Test

```bash
pytest test_main.py -v
# Should pass all 17 tests
```

## Try It

```bash
# Create order
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{"product_id": "prod_001", "quantity": 5}'

# Health check
curl http://localhost:8000/health
```

## What's Demonstrated

**All 5 Layers:**
- ✅ Inputs: Pydantic validation
- ✅ Logic: Pure functions (discounts, inventory)
- ✅ Outputs: Response formatting
- ✅ Failsafes: Retry + circuit breaker
- ✅ Telemetry: Structured logging (structlog)

**Test Coverage:**
- 17 tests covering happy path, failures, recovery
- Maps to test_matrix specifications

**Patterns:**
- Input validation without business logic
- Pure business logic (no I/O)
- I/O in outputs only
- Circuit breaker implementation
- Retry with idempotency check
- Structured event logging
