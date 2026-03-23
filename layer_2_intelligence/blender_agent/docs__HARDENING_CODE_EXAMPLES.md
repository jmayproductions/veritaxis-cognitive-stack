# 🔄 HARDENING: BEFORE & AFTER CODE EXAMPLES

**Complete Code Transformation Guide**

---

## Example 1: Path Traversal Prevention
### unreal_export_module.py - Export Handler

#### ❌ BEFORE (VULNERABLE)
```python
def _handle_export_for_unreal(self, params: Dict) -> Dict:
    """Export to Unreal Engine (UNSAFE)."""
    try:
        # VULNERABILITY: No path validation!
        output_path = params.get("output_path")
        
        # User could pass: "../../../etc/passwd"
        # Or: "C:\\Users\\Passwords\\secret.fbx"
        # Would write to arbitrary locations!
        
        export_fbx(output_path)
        
        return {
            "success": True,
            "exported_file": output_path
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
```

**Risks**:
- 🔴 Write to any file system location
- 🔴 Overwrite critical system files
- 🔴 Path traversal attacks (../../../)
- 🔴 No parent directory creation checks

#### ✅ AFTER (HARDENED)
```python
from blender_agent.core.hardening import SecurePathValidator

class UnrealExportModule(BaseModule):
    def __init__(self):
        super().__init__()
        # Initialize path validator with allowed roots
        self.path_validator = SecurePathValidator(
            allowed_roots=[self.config.get("export_root", "./exports")]
        )
        self._register_commands()
    
    def _handle_export_for_unreal(self, params: Dict) -> Dict:
        """Export to Unreal Engine (SAFE)."""
        try:
            # HARDENED: Validate path before use
            try:
                safe_path = self.path_validator.validate_export_path(
                    params.get("output_path", "")
                )
            except ValueError as e:
                return {
                    "success": False,
                    "error": f"Invalid export path: {e}"
                }
            
            # Path is now validated:
            # ✓ Resolved to absolute path
            # ✓ Inside allowed roots
            # ✓ No suspicious characters
            # ✓ Parent directories exist
            
            export_fbx(str(safe_path))
            
            return {
                "success": True,
                "exported_file": str(safe_path)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
```

**Security Improvements**:
- ✅ Path validation against whitelist
- ✅ Path traversal blocked
- ✅ Absolute path resolution
- ✅ Character validation
- ✅ Clear error messages

---

## Example 2: Code Injection Prevention
### unreal_export_module.py - Script Generation

#### ❌ BEFORE (VULNERABLE)
```python
def generate_ue_import_script(self, assets: List[Dict]) -> str:
    """Generate UE Python import script (UNSAFE)."""
    
    # VULNERABILITY: Direct string interpolation!
    script = f"""
import unreal

# Import assets
assets = {json.dumps(assets)}  # Safe so far...

lib = unreal.EditorAssetLibrary()
for asset in assets:
    asset_path = asset['path']  # This comes from user!
    # If asset_path contains quotes and code:
    # asset_path = "test'; DROP TABLE --"
    # This line becomes:
    # lib.load_asset("test'; DROP TABLE --")
    # And could execute arbitrary code!
    lib.load_asset(asset_path)
"""
    
    return script

# Example attack:
malicious_asset = {
    "path": "C:\\Assets\\model.fbx'; print('HACKED'); '"
}
script = generate_ue_import_script([malicious_asset])
# Generated script would execute: print('HACKED')
```

**Risks**:
- 🔴 Code injection in generated scripts
- 🔴 Unreal Python API abuse
- 🔴 Arbitrary code execution
- 🔴 No validation of asset data

#### ✅ AFTER (HARDENED)
```python
from blender_agent.core.hardening import SafeScriptGenerator

def generate_ue_import_script(self, assets: List[Dict]) -> str:
    """Generate UE Python import script (SAFE)."""
    
    # HARDENED: Use SafeScriptGenerator with JSON
    # All data is serialized via JSON, not interpolated
    
    script = SafeScriptGenerator.generate_unreal_script(assets)
    
    # Generated script looks like:
    """
import unreal
import json

# All data passed safely via JSON string
ASSET_DATA = json.loads('''
[
  {"path": "C:\\\\Assets\\\\model.fbx"; print('HACKED'); '"}}
]
''')

lib = unreal.EditorAssetLibrary()
for asset in ASSET_DATA:
    # asset['path'] is guaranteed safe string from JSON
    asset_path = asset.get('path', '')
    if asset_path:
        lib.load_asset(asset_path)
    """
    
    # Even malicious input becomes safe string data:
    # asset_path = "C:\\Assets\\model.fbx'; print('HACKED'); '"
    # No code execution possible!
    
    return script
```

**Security Improvements**:
- ✅ JSON-based data passing (no string interpolation)
- ✅ Code injection impossible
- ✅ All user data treated as data, not code
- ✅ Safe even with malicious input

---

## Example 3: Resource Exhaustion Prevention
### gis_terrain_module.py - Terrain Generation

#### ❌ BEFORE (VULNERABLE)
```python
def _handle_create_terrain_preset(self, params: Dict) -> Dict:
    """Create terrain from preset (UNSAFE)."""
    
    # VULNERABILITY: No bounds checking!
    name = params.get("name", "Terrain")
    preset = params.get("preset", "hills")
    
    # User could pass:
    subdivisions = params.get("subdivisions", 256)  # Could be 100000!
    octaves = params.get("octaves", 4)  # Could be 1000!
    amplitude = params.get("amplitude", 0.5)
    
    # With subdivisions=1024, octaves=8:
    # Memory needed: 1024² × 4 bytes × 8 = ~33MB
    # But with subdivisions=10000, octaves=100:
    # Memory needed: 10000² × 4 × 100 = ~40GB!
    # System crashes!
    
    terrain_mesh = create_terrain_grid(
        name=name,
        subdivisions=subdivisions,  # No bounds!
        octaves=octaves,  # No bounds!
        amplitude=amplitude  # No bounds!
    )
    
    return {"success": True, "terrain_mesh": name}
```

**Risks**:
- 🔴 DoS via large subdivisions (gigabyte meshes)
- 🔴 DoS via large octaves (exponential growth)
- 🔴 System memory exhaustion
- 🔴 No memory estimation
- 🔴 Crashes from out-of-memory errors

#### ✅ AFTER (HARDENED)
```python
from blender_agent.core.hardening import BoundedParameterValidator

class GISTerrainModule(BaseModule):
    def __init__(self):
        super().__init__()
        self.param_validator = BoundedParameterValidator()
        self._register_commands()
    
    def _handle_create_terrain_preset(self, params: Dict) -> Dict:
        """Create terrain from preset (SAFE)."""
        
        try:
            # HARDENED: Validate and bound all parameters
            validated = self.param_validator.validate_parameters(params)
            
            # All parameters now in safe ranges:
            # subdivisions: 32-1024 (safe)
            # octaves: 1-8 (safe)
            # amplitude: 0.01-10.0 (safe)
            
            # Estimate memory usage
            memory_mb = self.param_validator.estimate_memory_usage(validated)
            
            if memory_mb > 2000:  # 2GB limit
                return {
                    "success": False,
                    "error": f"Would use ~{memory_mb:.0f}MB, exceeds 2GB limit"
                }
            
            # All safe to use now
            name = validated.get("name", "Terrain")
            subdivisions = validated["subdivisions"]  # 32-1024
            octaves = validated["octaves"]  # 1-8
            amplitude = validated["amplitude"]  # 0.01-10.0
            
            terrain_mesh = create_terrain_grid(
                name=name,
                subdivisions=subdivisions,
                octaves=octaves,
                amplitude=amplitude
            )
            
            return {
                "success": True,
                "terrain_mesh": name,
                "memory_used_mb": memory_mb
            }
        
        except ValueError as e:
            return {"success": False, "error": str(e)}
```

**Security Improvements**:
- ✅ All parameters bounds-checked
- ✅ Memory estimation before processing
- ✅ Safe limits (2GB max)
- ✅ Clear error messages
- ✅ No resource exhaustion possible

---

## Example 4: Input Validation
### mesh_utils_module.py - Mesh Analysis

#### ❌ BEFORE (VULNERABLE)
```python
def _handle_analyze_mesh(self, params: Dict) -> Dict:
    """Analyze mesh (UNSAFE)."""
    
    # VULNERABILITY: No validation!
    object_name = params["object_name"]  # What if None or invalid?
    
    try:
        # If object_name = None
        mesh_obj = scene.objects[object_name]  # TypeError!
        
        # If object_name = "NonExistent"
        mesh_obj = scene.objects[object_name]  # KeyError!
        
        # If object_name points to a lamp, camera, etc.
        mesh = mesh_obj.data  # Not a mesh!
        
        # If mesh is empty
        vertex_count = len(mesh.vertices)  # 0, causes issues!
        
        # Unhandled exceptions crash the agent
        analysis = {
            "vertices": vertex_count,
            "faces": len(mesh.polygons)
        }
        
        return {"success": True, "analysis": analysis}
    
    except Exception as e:
        # Generic error handling, no details
        return {"success": False, "error": str(e)}
```

**Risks**:
- 🔴 TypeError if None passed
- 🔴 KeyError if object doesn't exist
- 🔴 TypeError if object isn't a mesh
- 🔴 Logic errors if mesh is empty
- 🔴 Poor error messages
- 🔴 Agent crashes on bad input

#### ✅ AFTER (HARDENED)
```python
from blender_agent.core.hardening import MeshObjectValidator

class MeshUtilsModule(BaseModule):
    def __init__(self):
        super().__init__()
        self.mesh_validator = MeshObjectValidator()
        self._register_commands()
    
    def _handle_analyze_mesh(self, params: Dict) -> Dict:
        """Analyze mesh (SAFE)."""
        
        try:
            object_name = params.get("object_name")
            
            # HARDENED: Validate mesh object
            try:
                validation = self.mesh_validator.validate_mesh_object(
                    object_name
                )
            except ValueError as e:
                return {
                    "success": False,
                    "error": f"Invalid mesh: {e}"
                }
            
            # Validation ensures:
            # ✓ object_name is non-empty string
            # ✓ Object exists in scene
            # ✓ Object is a mesh (not camera, lamp, etc.)
            # ✓ Mesh has vertices
            # ✓ Mesh has faces
            
            mesh_obj = validation["object"]
            mesh = validation["mesh"]
            
            # All safe to use
            analysis = {
                "vertices": validation["vertex_count"],
                "faces": validation["face_count"],
                "is_valid": True
            }
            
            return {
                "success": True,
                "analysis": analysis
            }
        
        except Exception as e:
            # Detailed error message
            return {
                "success": False,
                "error": f"Unexpected error: {e}",
                "error_type": type(e).__name__
            }
```

**Security Improvements**:
- ✅ Input type validation
- ✅ Object existence check
- ✅ Mesh type verification
- ✅ Geometry validation
- ✅ Detailed error messages
- ✅ Robust error handling

---

## Example 5: Rate Limiting
### llm_intent.py - Intent Processor

#### ❌ BEFORE (VULNERABLE)
```python
class LLMIntentProcessor:
    """Process natural language intents (UNSAFE)."""
    
    def process_intent(self, text: str) -> ParsedIntent:
        """Process intent (NO RATE LIMITING)."""
        
        # VULNERABILITY: No rate limiting!
        # Attacker could call this 1000x per second
        # CPU usage goes to 100%
        # Service becomes unavailable
        
        # Process request (CPU-intensive)
        intent = self._classify_intent(text)
        entities = self._extract_entities(text)
        
        return ParsedIntent(
            category=intent,
            entities=entities
        )

# Attack:
import asyncio
import concurrent.futures

async def dos_attack():
    processor = LLMIntentProcessor()
    
    # Send 10,000 requests per second
    with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
        futures = []
        for i in range(10000):
            future = executor.submit(processor.process_intent, "create cube")
            futures.append(future)
        
        # All processed without rate limiting
        # System becomes unresponsive
        await asyncio.gather(*futures)
```

**Risks**:
- 🔴 DDoS attacks via rapid API calls
- 🔴 No per-user limits
- 🔴 CPU exhaustion
- 🔴 Service degradation
- 🔴 No throttling

#### ✅ AFTER (HARDENED)
```python
from blender_agent.core.hardening import RateLimiter

class LLMIntentProcessor:
    """Process natural language intents (SAFE)."""
    
    def __init__(self, max_intents_per_second: float = 10.0):
        """Initialize with rate limiting."""
        super().__init__()
        # Limit to 10 intents/second per user
        self.rate_limiter = RateLimiter(max_per_second=max_intents_per_second)
        self._register_commands()
    
    def process_intent(
        self,
        text: str,
        user_id: str = "default"
    ) -> ParsedIntent:
        """Process intent with rate limiting (SAFE)."""
        
        # HARDENED: Check rate limit first
        allowed, error = self.rate_limiter.check_rate_limit(user_id)
        
        if not allowed:
            raise RuntimeError(f"Rate limit exceeded: {error}")
        
        # Rate limit passed, safe to process
        intent = self._classify_intent(text)
        entities = self._extract_entities(text)
        
        return ParsedIntent(
            category=intent,
            entities=entities
        )

# Attack attempt now:
import asyncio

async def dos_attack_blocked():
    processor = LLMIntentProcessor(max_intents_per_second=10.0)
    
    # Try to send 10,000 requests per second
    for i in range(100):
        try:
            result = processor.process_intent(
                "create cube",
                user_id="attacker"
            )
        except RuntimeError as e:
            print(f"Request {i} blocked: {e}")
            # "Rate limit exceeded. Wait 5.2s before next intent"
            break
    
    # Only first 10 requests allowed
    # Rest are blocked with clear error message
    # Service remains responsive
```

**Security Improvements**:
- ✅ Per-user rate limiting
- ✅ Configurable limits
- ✅ DDoS protection
- ✅ Retry time calculation
- ✅ Clear error messages
- ✅ CPU protection

---

## Example 6: CRS Code Injection
### gis_terrain_module.py - Georeferencing

#### ❌ BEFORE (VULNERABLE)
```python
def _handle_georef_scene(self, params: Dict) -> Dict:
    """Set scene georeferencing (UNSAFE)."""
    
    # VULNERABILITY: No CRS validation!
    crs_code = params.get("crs_code", "EPSG:4326")
    latitude = params.get("latitude", 0.0)
    longitude = params.get("longitude", 0.0)
    
    # User could pass:
    # crs_code = "'; DROP TABLE --"
    # crs_code = "EPSG:999999"  (invalid)
    # latitude = 500 (out of range)
    # longitude = 900 (out of range)
    
    # Direct use in transformation
    transform_scene_coords(crs_code, latitude, longitude)
    
    return {"success": True}
```

**Risks**:
- 🔴 SQL/command injection via CRS code
- 🔴 Invalid EPSG codes
- 🔴 Out-of-range coordinates
- 🔴 Data corruption
- 🔴 No validation

#### ✅ AFTER (HARDENED)
```python
from blender_agent.core.hardening import GISCoordinateValidator

class GISTerrainModule(BaseModule):
    def __init__(self):
        super().__init__()
        self.gis_validator = GISCoordinateValidator()
        self._register_commands()
    
    def _handle_georef_scene(self, params: Dict) -> Dict:
        """Set scene georeferencing (SAFE)."""
        
        try:
            # HARDENED: Validate CRS code
            crs_code = self.gis_validator.validate_crs_code(
                params.get("crs_code", "EPSG:4326")
            )
            
            # HARDENED: Validate coordinates
            latitude, longitude = self.gis_validator.validate_coordinates(
                params.get("latitude", 0.0),
                params.get("longitude", 0.0)
            )
            
            # All validated:
            # ✓ CRS code is valid EPSG code or known alias
            # ✓ Latitude in [-90, 90]
            # ✓ Longitude in [-180, 180]
            # ✓ No injection possible
            
            transform_scene_coords(crs_code, latitude, longitude)
            
            return {
                "success": True,
                "crs": crs_code,
                "location": [latitude, longitude]
            }
        
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid georeferencing: {e}"
            }
```

**Security Improvements**:
- ✅ CRS code whitelist validation
- ✅ Coordinate range checking
- ✅ Injection prevention
- ✅ Clear error messages
- ✅ Data integrity

---

## Example 7: Subprocess Timeout
### executor.py - Blender Execution

#### ❌ BEFORE (VULNERABLE)
```python
def execute_blender_script(self, script_path: str) -> Tuple[str, str, int]:
    """Execute Blender script (UNSAFE)."""
    
    # VULNERABILITY: No timeout!
    proc = subprocess.Popen(
        [self.blender_exe, "--background", "--python", script_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # If script hangs forever (infinite loop, deadlock, etc.)
    # This call blocks FOREVER
    stdout, stderr = proc.communicate()  # No timeout!
    
    # Agent is now frozen waiting for Blender
    # Can't process other requests
    # System appears to hang
    
    return stdout, stderr, proc.returncode

# Example hang:
# Script contains: while True: pass
# proc.communicate() waits forever
# Agent is stuck
```

**Risks**:
- 🔴 Infinite script waits
- 🔴 System hangs
- 🔴 No timeout protection
- 🔴 Agent becomes unresponsive
- 🔴 No cleanup on timeout

#### ✅ AFTER (HARDENED)
```python
from blender_agent.core.hardening import SafeSubprocessExecutor

def execute_blender_script(
    self,
    script_path: str,
    timeout_seconds: float = 300.0  # 5 minute default
) -> Tuple[str, str, int]:
    """Execute Blender script (SAFE)."""
    
    try:
        # HARDENED: Use SafeSubprocessExecutor with timeout
        stdout, stderr, returncode = SafeSubprocessExecutor.execute_with_timeout(
            [self.blender_exe, "--background", "--python", script_path],
            timeout_seconds=timeout_seconds
        )
        
        return stdout, stderr, returncode
    
    except RuntimeError as e:
        # Timeout occurred - process was killed
        return "", str(e), -1

# Example with timeout:
# Script contains: while True: pass
# After 300 seconds (5 min), timeout triggers
# Process is killed
# Error returned: "Blender execution timeout after 300s. Process killed."
# Agent continues normally
# No system hang
```

**Security Improvements**:
- ✅ Configurable timeout (default 5 min)
- ✅ Process termination on timeout
- ✅ Clean error handling
- ✅ Agent responsiveness maintained
- ✅ No system hangs

---

## Summary of Transformations

| Vulnerability | Before | After | Effort |
|---|---|---|---|
| **Path Traversal** | Direct file access | SecurePathValidator | 10 min |
| **Code Injection** | String interpolation | JSON serialization | 15 min |
| **Resource Exhaustion** | No bounds | BoundedParameterValidator | 15 min |
| **Input Validation** | None | MeshObjectValidator | 10 min |
| **Rate Limiting** | None | RateLimiter | 10 min |
| **Data Injection** | Direct use | GISCoordinateValidator | 10 min |
| **Subprocess Timeout** | No timeout | SafeSubprocessExecutor | 10 min |

**Total Transformation Time**: ~80 minutes for all 7 areas

---

## Key Patterns

### Pattern 1: Always Validate Input
```python
# ❌ Before
value = params.get("name")
use_value(value)

# ✅ After
value = validator.validate_something(params.get("name"))
use_value(value)
```

### Pattern 2: Use Structured Data
```python
# ❌ Before
script = f"execute('{user_data}')"

# ✅ After
script = generator.generate_script({"data": user_data})
```

### Pattern 3: Check Before Processing
```python
# ❌ Before
process_operation(params)

# ✅ After
allowed, error = check_limit(user_id)
if not allowed:
    raise error
process_operation(validated_params)
```

### Pattern 4: Handle Timeouts
```python
# ❌ Before
result = blocking_call()

# ✅ After
result = execute_with_timeout(blocking_call, timeout=300)
```

---

## Conclusion

**All 7 HIGH-priority vulnerabilities can be eliminated with:
- Proper input validation
- JSON-based data serialization
- Parameter bounds checking
- Timeout protection
- Clear error handling

**Effort**: ~2 hours total for all transformations  
**Impact**: Eliminates all security-critical issues  
**Maintenance**: Add validators once, use everywhere  

