import sys
import os

# Add root to path so we can import 'mayskull' directly
# Assumes script is in MaySkull_Core/scripts
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

def verify():
    print("Verifying MaySkull Installation...")
    print(f"Python: {sys.version}")
    
    try:
        # 1. Package Root
        import mayskull
        print(f"✅ mayskull namespace loaded (v{mayskull.__version__})")
        
        # 2. Config System
        from mayskull.common.config import config
        print(f"✅ Configuration loaded (env: {config.core.environment})")
        
        # 3. Core Logic (Legacy S_TIER)
        # We need to ensure the imports inside this module work (e.g. they don't look for S_TIER_LLM_CORE)
        from mayskull.core.reliability import CircuitBreaker
        cb = CircuitBreaker("test-circuit")
        print(f"✅ Core Component (CircuitBreaker) instantiated")
        
        # 4. Integration Layer
        try:
            # Depending on what was previously in mayskull_integration_core
            import mayskull.integration as integration
            print(f"✅ Integration Layer accessible")
        except ImportError as e:
            print(f"⚠️ Integration Layer issue: {e}")
            
        print("\nSUCCESS: MaySkull Core is consolidated and importable.")
        return True
        
    except ImportError as e:
        print(f"❌ IMPORT FAILURE: {e}")
        return False
    except Exception as e:
        print(f"❌ RUNTIME FAILURE: {e}")
        return False

if __name__ == "__main__":
    if verify():
        sys.exit(0)
    else:
        sys.exit(1)
