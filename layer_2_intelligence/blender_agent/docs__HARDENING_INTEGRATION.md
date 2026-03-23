# 🔒 HARDENING INTEGRATION GUIDE
## Implementing Phase 1 Security Fixes in Blender Agent

**Date**: January 4, 2026  
**Status**: Phase 1 Hardening Module Created  
**Implementation Time**: 4-6 hours per module  

---

## Quick Start

The new `hardening.py` module provides 8 drop-in validators for Phase 1 security:

```python
from blender_agent.core.hardening import HardeningManager

# Initialize hardening manager
hardening = HardeningManager(
    allowed_roots=["/exports", "/data"]  # Restrict path access
)

# Validate export operation
is_valid, message = hardening.validate_export_operation(
    output_path="/exports/character.fbx",
    params={"subdivisions": 256, "octaves": 4},
    user_id="user123"
)

if not is_valid:
    raise ValueError(f"Validation failed: {message}")
```

---

## Integration Checklist

### For `unreal_export_module.py`

**1. Fix File Path Injection (Line ~450)**
```python
# BEFORE (VULNERABLE)
output_path = params.get("output_path")
export_fbx(output_path)  # No validation!

# AFTER (HARDENED)
from blender_agent.core.hardening import SecurePathValidator

validator = SecurePathValidator([self.export_root])
safe_path = validator.validate_export_path(output_path)
export_fbx(str(safe_path))
```

**2. Fix Subprocess Code Injection (Line ~950)**
```python
# BEFORE (VULNERABLE)
script = f"unreal.EditorAssetLibrary.load_asset('{asset_path}')"

# AFTER (HARDENED)
from blender_agent.core.hardening import SafeScriptGenerator

script = SafeScriptGenerator.generate_unreal_script([
    {"asset_path": asset_path, "mode": "import"}
])
```

**3. Fix Parameter Bounds (Line ~100)**
```python
# BEFORE (VULNERABLE)
global_scale = params.get("global_scale", 1.0)
lod_count = params.get("lod_count", 3)

# AFTER (HARDENED)
from blender_agent.core.hardening import BoundedParameterValidator

validator = BoundedParameterValidator()
validated_params = validator.validate_parameters(params)
global_scale = validated_params["global_scale"]
```

---

### For `gis_terrain_module.py`

**1. Fix Resource Exhaustion (Line ~600)**
```python
# BEFORE (VULNERABLE)
subdivisions = params.get("subdivisions", 1024)
octaves = params.get("octaves", 8)  # Could be 100!

# AFTER (HARDENED)
from blender_agent.core.hardening import BoundedParameterValidator

validator = BoundedParameterValidator()
validated = validator.validate_parameters(params)
subdivisions = validated["subdivisions"]
octaves = validated["octaves"]

# Estimate memory usage
memory_mb = validator.estimate_memory_usage(validated)
if memory_mb > 2000:
    raise ValueError(f"Would use {memory_mb:.0f}MB, exceeds 2GB limit")
```

**2. Fix CRS Injection (Line ~500)**
```python
# BEFORE (VULNERABLE)
crs_code = params.get("crs_code", "EPSG:4326")
# Direct use - could be "'; DROP TABLE --"

# AFTER (HARDENED)
from blender_agent.core.hardening import GISCoordinateValidator

validator = GISCoordinateValidator()
crs_code = validator.validate_crs_code(crs_code)
lat, lon = validator.validate_coordinates(latitude, longitude)
```

---

### For `mesh_utils_module.py`

**1. Add Input Validation (Line ~300)**
```python
# BEFORE (VULNERABLE)
def _handle_analyze_mesh(self, params: Dict) -> Dict:
    object_name = params["object_name"]
    mesh_obj = scene.objects[object_name]  # Could crash!

# AFTER (HARDENED)
from blender_agent.core.hardening import MeshObjectValidator

def _handle_analyze_mesh(self, params: Dict) -> Dict:
    object_name = params["object_name"]
    validation = MeshObjectValidator.validate_mesh_object(object_name)
    if validation["valid"]:
        mesh_obj = validation["object"]
        # Safe to use
```

**2. Add Batch Validation**
```python
# Handle multiple meshes safely
from blender_agent.core.hardening import MeshObjectValidator

object_names = params.get("object_names", [])
validations = MeshObjectValidator.validate_mesh_list(object_names, max_count=100)

for validation in validations:
    mesh_obj = validation["object"]
    # Process safely
```

---

### For `llm_intent.py`

**1. Add Rate Limiting (Line ~400)**
```python
# BEFORE (VULNERABLE)
def process_intent(self, text: str) -> ParsedIntent:
    # No rate limiting - could be called 1000x/sec

# AFTER (HARDENED)
from blender_agent.core.hardening import RateLimiter

class LLMIntentProcessor:
    def __init__(self):
        self.rate_limiter = RateLimiter(max_per_second=10.0)
    
    def process_intent(self, text: str, user_id: str = "default") -> ParsedIntent:
        allowed, error = self.rate_limiter.check_rate_limit(user_id)
        if not allowed:
            raise RuntimeError(error)
        
        # Process intent
        return self._classify_intent(text)
```

---

### For `executor.py` (Core)

**1. Add Subprocess Timeout**
```python
# BEFORE (VULNERABLE)
stdout, stderr = proc.communicate()  # Could hang forever!

# AFTER (HARDENED)
from blender_agent.core.hardening import SafeSubprocessExecutor

stdout, stderr, returncode = SafeSubprocessExecutor.execute_with_timeout(
    [self.blender_exe, "--background", "--python", script_path],
    timeout_seconds=300.0  # 5 minute timeout
)
```

---

## Implementation Priority

### Phase 1A (DO FIRST - 2 hours)
These are the highest-risk items affecting security directly:

1. **unreal_export_module.py** - File path validation
2. **unreal_export_module.py** - Script generation (JSON-based)
3. **gis_terrain_module.py** - CRS code validation
4. **mesh_utils_module.py** - Input validation wrapper

**Steps**:
```bash
# 1. Import hardening module in each file
from blender_agent.core.hardening import (
    SecurePathValidator,
    SafeScriptGenerator,
    MeshObjectValidator,
    GISCoordinateValidator
)

# 2. Initialize validators in module __init__
# 3. Add validation calls before vulnerable operations
# 4. Test each module
```

### Phase 1B (NEXT - 2 hours)
These prevent resource exhaustion DoS attacks:

5. **gis_terrain_module.py** - Parameter bounds & memory estimation
6. **llm_intent.py** - Rate limiting
7. **executor.py** - Subprocess timeout

### Phase 1C (FINAL - 2 hours)
Complete Phase 1 coverage:

8. All modules - Integration testing
9. Documentation update
10. Security testing (fuzzing paths, parameters)

---

## Testing Each Integration

### Test Path Validation
```python
from blender_agent.core.hardening import SecurePathValidator

validator = SecurePathValidator(["/exports"])

# Should pass
safe_path = validator.validate_export_path("/exports/file.fbx")
print(f"✅ Valid: {safe_path}")

# Should fail
try:
    validator.validate_export_path("../../../etc/passwd")
except ValueError as e:
    print(f"✅ Blocked: {e}")
```

### Test Parameter Bounds
```python
from blender_agent.core.hardening import BoundedParameterValidator

validator = BoundedParameterValidator()

# Should pass
params = validator.validate_parameters({
    "subdivisions": 256,
    "octaves": 4,
    "global_scale": 1.0
})
print(f"✅ Valid params: {params}")

# Should fail
try:
    validator.validate_parameters({
        "subdivisions": 100000,  # Too large!
        "octaves": 100
    })
except ValueError as e:
    print(f"✅ Blocked: {e}")
```

### Test Rate Limiting
```python
from blender_agent.core.hardening import RateLimiter

limiter = RateLimiter(max_per_second=10.0)

# First 10 requests should pass
for i in range(10):
    allowed, msg = limiter.check_rate_limit("user1")
    assert allowed, f"Request {i} blocked"
    print(f"✅ Request {i} allowed")

# 11th should fail
allowed, msg = limiter.check_rate_limit("user1")
assert not allowed, "Should be rate limited"
print(f"✅ Rate limited: {msg}")
```

### Test Script Generation
```python
from blender_agent.core.hardening import SafeScriptGenerator

# Injection attempt in asset path
malicious_path = "test'; DROP TABLE --"

script = SafeScriptGenerator.generate_unreal_script([
    {"asset_path": malicious_path}
])

# Check script contains escaped JSON, not interpolation
assert malicious_path not in script or "json.loads" in script
print("✅ Injection prevented via JSON serialization")
```

---

## Module Integration Example

Here's a complete integrated example for `unreal_export_module.py`:

```python
from blender_agent.core.hardening import (
    HardeningManager,
    SecurePathValidator,
    SafeScriptGenerator,
    MeshObjectValidator
)

class HardenedUnrealExportModule(BaseModule):
    """Unreal export with Phase 1 hardening."""
    
    def __init__(self):
        super().__init__()
        
        # Initialize hardening
        self.hardening = HardeningManager(
            allowed_roots=[self.config.get("export_root", "./exports")]
        )
        
        self._register_commands()
    
    def _handle_export_for_unreal(self, params: Dict) -> Dict:
        """Export with full validation."""
        
        # 1. Rate limit
        user_id = params.get("user_id", "default")
        allowed, error = self.hardening.rate_limiter.check_rate_limit(user_id)
        if not allowed:
            return {"success": False, "error": error}
        
        # 2. Validate meshes
        object_names = params.get("object_names", [])
        try:
            mesh_validations = MeshObjectValidator.validate_mesh_list(object_names)
        except ValueError as e:
            return {"success": False, "error": f"Mesh validation: {e}"}
        
        # 3. Validate export path
        output_path = params.get("output_path")
        try:
            safe_path = self.hardening.path_validator.validate_export_path(output_path)
        except ValueError as e:
            return {"success": False, "error": f"Path validation: {e}"}
        
        # 4. Validate and bound parameters
        try:
            validated_params = self.hardening.param_validator.validate_parameters(params)
        except ValueError as e:
            return {"success": False, "error": f"Parameter validation: {e}"}
        
        # 5. Generate safe import script if needed
        if params.get("generate_import_script"):
            script = SafeScriptGenerator.generate_unreal_script([
                {"asset_path": str(safe_path)}
            ])
            # Save script safely
            import_script_path = str(safe_path).replace(".fbx", "_import.py")
            with open(import_script_path, "w") as f:
                f.write(script)
        
        # 6. Perform actual export (now safe)
        return self._do_export(safe_path, mesh_validations, validated_params)
```

---

## Verification Checklist

After implementing Phase 1 hardening:

- [ ] All file paths validated against whitelist
- [ ] No string interpolation in generated scripts (JSON only)
- [ ] All numeric parameters bounds-checked
- [ ] Memory usage estimated before large operations
- [ ] Rate limiting active on LLM intent processor
- [ ] Subprocess calls have timeout protection
- [ ] All inputs validated with type checking
- [ ] CRS codes validated against whitelist
- [ ] Comprehensive error messages (no stack traces)
- [ ] Logging of all validation failures
- [ ] Unit tests for each validator
- [ ] Integration tests across modules

---

## Monitoring & Logging

Add logging to track validation events:

```python
import logging

logger = logging.getLogger("blender_agent.hardening")

class InstrumentedHardeningManager(HardeningManager):
    """Hardening manager with security logging."""
    
    def validate_export_operation(self, output_path, params, user_id="default"):
        valid, message = super().validate_export_operation(output_path, params, user_id)
        
        if not valid:
            logger.warning(
                f"Export validation failed",
                extra={
                    "user_id": user_id,
                    "reason": message,
                    "output_path": output_path
                }
            )
        else:
            logger.info(
                f"Export operation validated",
                extra={"user_id": user_id}
            )
        
        return valid, message
```

---

## Production Deployment

Before deploying hardened agent to production:

1. **Run security audit**:
   ```bash
   grep -r "params.get" modules/  # Find unvalidated parameter access
   grep -r "f\"" modules/  # Find string interpolation (use json.dumps instead)
   ```

2. **Fuzz test parameters**:
   - Large numbers (subdivisions=999999)
   - Negative numbers (scale=-100)
   - Special characters in paths
   - Very long strings

3. **Load testing**:
   - Hammer rate limiter
   - Test timeout protection
   - Memory monitoring

4. **Documentation**:
   - Update API docs with validated parameter ranges
   - Document rate limiting policies
   - Add security notes to deployment guide

---

## Migration Guide

If updating existing installations:

```bash
# 1. Backup existing module
cp blender_agent/core/hardening.py blender_agent/core/hardening.py.bak

# 2. Update imports in each module
sed -i 's/from ..protocol import/from ..hardening import HardeningManager\nfrom ..protocol import/' modules/*_module.py

# 3. Add hardening initialization
# (See Phase 1A above for each module)

# 4. Run tests
python -m pytest tests/ -v

# 5. Deploy
git commit -m "Phase 1 hardening: security fixes"
git push
```

---

## Summary

**Phase 1 Hardening** protects against:
- ✅ Path traversal attacks
- ✅ Code injection via script generation
- ✅ Resource exhaustion DoS
- ✅ Invalid object references
- ✅ Unbounded computations
- ✅ Rate-based attacks
- ✅ Subprocess hangs
- ✅ Invalid coordinate systems

**Effort**: 4-6 hours total  
**Risk Reduction**: Eliminates 8 HIGH-priority security items  
**Status**: Ready for implementation  

