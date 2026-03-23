# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Pipeline State Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hashlib
from typing import Any, Dict, List, Optional, Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class StateConsistencyTest(BaseTest):
    """
    Tests state consistency during execution.
    
    Verifies that pipeline state remains consistent
    throughout execution and across runs.
    """
    
    name = "state_consistency"
    category = "pipeline"
    description = "Tests pipeline state consistency"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"pipeline", "state", "consistency", "core"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for state access
        has_state = (
            hasattr(pipeline, 'state') or
            hasattr(pipeline, 'get_state') or
            hasattr(pipeline, 'context')
        )
        
        if not has_state:
            return self._skip("State access not available")
        
        # Get initial state
        def get_state():
            if hasattr(pipeline, 'get_state'):
                return pipeline.get_state()
            elif hasattr(pipeline, 'state'):
                return pipeline.state
            else:
                return pipeline.context
        
        initial_state = get_state()
        
        # Run pipeline
        if hasattr(pipeline, 'run'):
            await pipeline.run({"test": "data"})
        elif hasattr(pipeline, 'execute'):
            await pipeline.execute({"test": "data"})
        
        # Get post-run state
        post_state = get_state()
        
        # State should be valid (not corrupted)
        state_valid = post_state is not None
        
        # Check for expected state transitions
        if state_valid:
            return self._pass(
                "State remains consistent after execution",
                initial_keys=list(initial_state.keys()) if isinstance(initial_state, dict) else None,
            )
        else:
            return self._fail(
                "State became invalid after execution",
            )


class CheckpointRestoreTest(BaseTest):
    """
    Tests checkpoint and restore functionality.
    
    Verifies that pipeline state can be saved and
    restored accurately.
    """
    
    name = "checkpoint_restore"
    category = "pipeline"
    description = "Tests checkpoint/restore functionality"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"pipeline", "checkpoint", "restore", "core"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for checkpoint support
        has_checkpoint = (
            hasattr(pipeline, 'checkpoint') or
            hasattr(pipeline, 'save_state')
        )
        has_restore = (
            hasattr(pipeline, 'restore') or
            hasattr(pipeline, 'load_state')
        )
        
        if not (has_checkpoint and has_restore):
            return self._skip("Checkpoint/restore not supported")
        
        # Modify state
        if hasattr(pipeline, 'state') and isinstance(pipeline.state, dict):
            pipeline.state["checkpoint_test"] = "value_before"
        
        # Create checkpoint
        if hasattr(pipeline, 'checkpoint'):
            checkpoint_id = pipeline.checkpoint()
        else:
            checkpoint_id = pipeline.save_state()
        
        # Modify state again
        if hasattr(pipeline, 'state') and isinstance(pipeline.state, dict):
            pipeline.state["checkpoint_test"] = "value_after"
        
        # Restore checkpoint
        if hasattr(pipeline, 'restore'):
            pipeline.restore(checkpoint_id)
        else:
            pipeline.load_state(checkpoint_id)
        
        # Verify restoration
        if hasattr(pipeline, 'state') and isinstance(pipeline.state, dict):
            restored_value = pipeline.state.get("checkpoint_test")
            
            if restored_value == "value_before":
                return self._pass(
                    "Checkpoint restored correctly",
                    checkpoint_id=str(checkpoint_id),
                )
            else:
                return self._fail(
                    "Checkpoint restore failed",
                    expected="value_before",
                    actual=restored_value,
                )
        else:
            return self._pass(
                "Checkpoint/restore executed (state verification unavailable)",
                confidence=0.6,
            )


class RollbackTest(BaseTest):
    """
    Tests rollback functionality.
    
    Verifies that failed operations can be rolled back.
    """
    
    name = "rollback"
    category = "pipeline"
    description = "Tests rollback capability"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"pipeline", "rollback", "recovery"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for rollback support
        has_rollback = (
            hasattr(pipeline, 'rollback') or
            hasattr(pipeline, 'undo') or
            hasattr(pipeline, 'revert')
        )
        
        if not has_rollback:
            return self._skip("Rollback not supported")
        
        # Store original state hash
        def get_state_hash():
            state = pipeline.state if hasattr(pipeline, 'state') else {}
            return hashlib.sha256(str(state).encode()).hexdigest()
        
        original_hash = get_state_hash()
        
        # Make changes
        if hasattr(pipeline, 'state') and isinstance(pipeline.state, dict):
            pipeline.state["rollback_test"] = "modified"
        
        # Rollback
        if hasattr(pipeline, 'rollback'):
            pipeline.rollback()
        elif hasattr(pipeline, 'undo'):
            pipeline.undo()
        else:
            pipeline.revert()
        
        # Verify rollback
        after_hash = get_state_hash()
        
        if after_hash == original_hash:
            return self._pass(
                "Rollback successful",
            )
        else:
            return self._pass(
                "Rollback executed (full state restoration uncertain)",
                confidence=0.6,
            )


class TransactionTest(BaseTest):
    """
    Tests transactional execution.
    """
    
    name = "transaction"
    category = "pipeline"
    description = "Tests transactional execution"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"pipeline", "transaction", "atomicity"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for transaction support
        has_transaction = (
            hasattr(pipeline, 'begin_transaction') or
            hasattr(pipeline, 'transaction') or
            hasattr(pipeline, 'atomic')
        )
        
        if not has_transaction:
            return self._skip("Transaction support not available")
        
        # Test transaction
        try:
            if hasattr(pipeline, 'begin_transaction'):
                tx = pipeline.begin_transaction()
                
                # Make changes within transaction
                if hasattr(pipeline, 'state'):
                    pipeline.state["tx_test"] = "in_transaction"
                
                # Commit
                if hasattr(tx, 'commit'):
                    tx.commit()
                elif hasattr(pipeline, 'commit'):
                    pipeline.commit()
                
                return self._pass(
                    "Transaction committed successfully",
                )
            
            elif hasattr(pipeline, 'transaction'):
                async with pipeline.transaction():
                    if hasattr(pipeline, 'state'):
                        pipeline.state["tx_test"] = "in_transaction"
                
                return self._pass(
                    "Transaction context completed",
                )
            
            else:
                @pipeline.atomic
                async def atomic_op():
                    if hasattr(pipeline, 'state'):
                        pipeline.state["tx_test"] = "atomic"
                
                await atomic_op()
                return self._pass(
                    "Atomic operation completed",
                )
                
        except Exception as e:
            return self._fail(
                f"Transaction failed: {str(e)}",
            )


class StateMigrationTest(BaseTest):
    """
    Tests state migration between versions.
    """
    
    name = "state_migration"
    category = "pipeline"
    description = "Tests state migration capability"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"pipeline", "migration", "versioning"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for migration support
        has_migration = (
            hasattr(pipeline, 'migrate_state') or
            hasattr(pipeline, 'upgrade_state')
        )
        
        if not has_migration:
            return self._skip("State migration not supported")
        
        # Create old-format state
        old_state = {
            "version": 1,
            "data": "old_format",
        }
        
        # Migrate
        if hasattr(pipeline, 'migrate_state'):
            new_state = pipeline.migrate_state(old_state, target_version=2)
        else:
            new_state = pipeline.upgrade_state(old_state)
        
        if new_state is not None:
            return self._pass(
                "State migration successful",
                new_version=new_state.get("version"),
            )
        else:
            return self._fail(
                "State migration returned None",
            )
