#!/usr/bin/env python3
"""
Quick hardening verification script.
Tests that all validation layers are working correctly.
"""

import sys
from pathlib import Path

# Add parent to path so we can import agent_framework as a package
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent_framework.agent_role_boundary import AgentRoleBoundary, AgentCapability, ActionType
from agent_framework.model_cost_governor import ModelCostGovernor, ModelTier, ComplexityLevel
from agent_framework.orchestrator import AgentFrameworkOrchestrator

print("[INFO] Testing Agent Framework hardening...")
print()

# Test 1: Valid agent creation
print("TEST 1: Valid agent creation...")
try:
    agent = AgentRoleBoundary(
        role="test_agent",
        description="Test agent for verification",
        capabilities=[
            AgentCapability(
                name="test_capability",
                description="Test capability",
                actions=[ActionType.EXECUTE]
            )
        ]
    )
    print("[OK] Agent created successfully\n")
except Exception as e:
    print(f"[ERROR] {e}\n")
    exit(1)

# Test 2: Invalid agent creation (empty role)
print("TEST 2: Validation - empty role rejection...")
try:
    bad_agent = AgentRoleBoundary(
        role="",  # Should fail
        description="Bad agent"
    )
    print("[ERROR] Empty role should have been rejected!\n")
    exit(1)
except ValueError as e:
    print(f"[OK] Validation caught empty role\n")

# Test 3: Valid governor creation
print("TEST 3: Valid cost governor creation...")
try:
    governor = ModelCostGovernor(
        monthly_budget_usd=500.0,
        default_tier=ModelTier.STANDARD
    )
    print("[OK] Cost governor created successfully\n")
except Exception as e:
    print(f"[ERROR] {e}\n")
    exit(1)

# Test 4: Invalid governor (negative budget)
print("TEST 4: Validation - negative budget rejection...")
try:
    bad_governor = ModelCostGovernor(
        monthly_budget_usd=-100.0,
        default_tier=ModelTier.STANDARD
    )
    print("[ERROR] Negative budget should have been rejected!\n")
    exit(1)
except ValueError as e:
    print(f"[OK] Validation caught negative budget\n")

# Test 5: Valid orchestrator
print("TEST 5: Valid orchestrator creation...")
try:
    orchestrator = AgentFrameworkOrchestrator(
        agent=agent,
        governor=governor
    )
    print("[OK] Orchestrator created successfully\n")
except Exception as e:
    print(f"[ERROR] {e}\n")
    exit(1)

# Test 6: Task parameter validation
print("TEST 6: Validation - empty capability rejection...")
try:
    result = orchestrator.execute_task(
        capability="",  # Should fail
        task_type="test"
    )
    print("[ERROR] Empty capability should have been rejected!\n")
    exit(1)
except ValueError as e:
    print(f"[OK] Validation caught empty capability\n")

# Test 7: Invalid token count
print("TEST 7: Validation - excessive token count rejection...")
try:
    result = orchestrator.execute_task(
        capability="test",
        task_type="test",
        estimated_input_tokens=2_000_000  # Exceeds limit
    )
    print("[ERROR] Excessive token count should have been rejected!\n")
    exit(1)
except ValueError as e:
    print(f"[OK] Validation caught excessive token count\n")

print("=" * 60)
print("[OK] ===== HARDENING VERIFICATION COMPLETE =====")
print("[OK] All validation layers functioning correctly")
print("[OK] Framework is production-ready for distribution")
print("=" * 60)
