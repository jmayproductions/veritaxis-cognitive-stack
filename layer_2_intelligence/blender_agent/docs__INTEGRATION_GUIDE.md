# Blender Agent - Integration Guide

## Complete Integration Reference for MaySkull & Production Systems

---

## 🔌 Integration Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    YOUR APPLICATION                           │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  Application Logic (Game Dev / ML / Content Pipeline) │  │
│  └──────────────────────┬─────────────────────────────────┘  │
│                         │                                     │
│                         ▼                                     │
│  ┌────────────────────────────────────────────────────────┐  │
│  │          Blender Agent Python API                      │  │
│  │  ┌──────────────────────────────────────────────────┐  │  │
│  │  │  BlenderAgent                                    │  │  │
│  │  │  ├─ execute(CommandEnvelope)                     │  │  │
│  │  │  ├─ execute_batch(List[CommandEnvelope])         │  │  │
│  │  │  └─ state, logger, cache                         │  │  │
│  │  └──────────────────────────────────────────────────┘  │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│              HEADLESS BLENDER EXECUTION                       │
│  subprocess: blender --background --python script.py          │
└──────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                   OUTPUT ARTIFACTS                            │
│  Images, 3D Models, Animations, Datasets, Metadata           │
└──────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Integration Examples

### 1. Basic Python Integration

```python
from blender_agent import BlenderAgent
from blender_agent.core.protocol import CommandEnvelope

# Initialize
agent = BlenderAgent(
    blender_path="/path/to/blender",  # Auto-detected if omitted
    work_dir="./output"
)
agent.initialize()

# Execute single command
result = agent.execute(CommandEnvelope(
    command="create_scene",
    module="scene",
    params={"name": "MyScene", "clear_existing": True}
))

# Check result
if result.success:
    print(f"Scene created: {result.result}")
else:
    print(f"Error: {result.error}")

# Cleanup
agent.shutdown()
```

### 2. Batch Processing Pipeline

```python
# Define workflow
workflow = [
    CommandEnvelope(command="create_scene", module="scene", 
                   params={"name": "ProductShot"}),
    
    CommandEnvelope(command="import_model", module="asset_import",
                   params={"file_path": "./models/product.fbx"}),
    
    CommandEnvelope(command="setup_lighting_preset", module="lighting",
                   params={"preset": "PRODUCT", "target": "product"}),
    
    CommandEnvelope(command="create_camera_array", module="camera_array",
                   params={"preset": "ORBITAL_32", "target": "product"}),
    
    CommandEnvelope(command="render_from_cameras", module="render",
                   params={"output_dir": "./renders/", "cameras": "all"})
]

# Execute batch
results = agent.execute_batch(workflow)

# Process results
for i, result in enumerate(results):
    print(f"Step {i+1}: {'✓' if result.success else '✗'}")
```

### 3. ML Dataset Generation

```python
# Generate training dataset with variations
dataset_config = CommandEnvelope(
    command="generate_pose_dataset",
    module="dataset_capture",
    params={
        "object_name": "Character",
        "output_dir": "./training_data/poses/",
        "poses": [
            {"name": "idle", "bone_rotations": {...}},
            {"name": "walk", "bone_rotations": {...}},
            {"name": "run", "bone_rotations": {...}}
        ],
        "camera_preset": "SPRITE_8",
        "resolution": [128, 128],
        "angles_per_pose": 8,
        "lighting_variations": 3
    }
)

result = agent.execute(dataset_config)

# Dataset structure:
# training_data/poses/
#   ├── idle_angle_0_light_0.png
#   ├── idle_angle_0_light_1.png
#   ├── ...
#   ├── metadata.json
```

---

## 🔧 Advanced Configuration

### Logging Configuration

```python
from blender_agent.core.logger import configure_logger, LogLevel

# Configure comprehensive logging
logger = configure_logger(
    name="MyApp_BlenderAgent",
    log_dir="./logs",
    log_level=LogLevel.DEBUG,
    enable_console=True,
    enable_file=True,
    structured_format=True
)

# Use logger
logger.info("Starting render pipeline", batch_size=100)
logger.start_timer("full_pipeline")

# ... execute work ...

logger.stop_timer("full_pipeline")
```

### State Management

```python
from blender_agent.core.state import BlenderState, ObjectState

# Initialize state tracking
state = BlenderState(state_dir="./state")

# Track scene changes
snapshot = state.create_snapshot("initial_setup")

# Update tracked objects
obj_state = ObjectState(
    name="MainCamera",
    type="CAMERA",
    location=[5, -5, 3],
    rotation=[60, 0, 45]
)
state.update_object(obj_state)

# Query state
current_objects = state.list_objects()
camera = state.get_object("MainCamera")

# Export state for reproducibility
state.export_state(Path("./state/scene_v1.json"))
```

### Caching for Performance

```python
from blender_agent.core.cache import CacheManager

# Initialize cache
cache = CacheManager(
    cache_dir="./cache",
    max_memory_size=200 * 1024 * 1024,  # 200MB
    default_ttl=3600  # 1 hour
)

# Cache expensive operations
cache_key = f"render_{object_name}_{angle}_{lighting}"
result = cache.get(cache_key)

if result is None:
    # Cache miss - perform render
    result = agent.execute(render_command)
    cache.set(cache_key, result, ttl=7200)

# View cache statistics
stats = cache.get_stats()
print(f"Hit rate: {stats['hit_rate']:.1f}%")
```

---

## 🎯 Production Patterns

### Error Handling & Recovery

```python
from blender_agent.core.validation import ValidationEngine

# Validate before render
validation_result = agent.execute(CommandEnvelope(
    command="validate_scene",
    module="validation",
    params={"checks": ["all"]}
))

if validation_result.result["issues"]:
    # Attempt auto-recovery
    recovery_result = agent.execute(CommandEnvelope(
        command="auto_recover",
        module="recovery",
        params={
            "issues": validation_result.result["issues"],
            "aggressive": False
        }
    ))
    
    if not all(r["success"] for r in recovery_result.result["recovered"]):
        # Manual intervention needed
        handle_unrecoverable_errors(recovery_result.result["failed"])
```

### Parallel Processing

```python
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def render_angle(angle: int, agent: BlenderAgent):
    """Render a single camera angle"""
    return agent.execute(CommandEnvelope(
        command="render_frame",
        module="render",
        params={
            "output_path": f"./output/frame_{angle:03d}.png",
            "camera": f"Camera_{angle}"
        }
    ))

# Parallel render (each with separate agent instance)
angles = range(0, 360, 10)
with ThreadPoolExecutor(max_workers=4) as executor:
    agents = [BlenderAgent(work_dir=f"./work_{i}") for i in range(4)]
    
    futures = [
        executor.submit(render_angle, angle, agents[i % len(agents)])
        for i, angle in enumerate(angles)
    ]
    
    results = [f.result() for f in futures]
    
    # Cleanup
    for agent in agents:
        agent.shutdown()
```

### Version Compatibility

```python
from blender_agent.core.version_manager import BlenderVersionManager

# Check Blender installation
version_mgr = BlenderVersionManager()
installations = version_mgr.find_installations()

if not installations:
    raise RuntimeError("No Blender installation found")

# Get best installation
best = version_mgr.get_best_installation(
    min_version=(3, 6, 0),
    prefer_latest=True
)

print(f"Using Blender {best.version}")
print(f"Features: {'Cycles X' if best.supports_cycles_x else 'Legacy Cycles'}")

# Check compatibility
compatible, missing = version_mgr.check_compatibility(
    required_features=['cycles_x', 'geometry_nodes_3'],
    installation=best
)

if not compatible:
    print(f"Warning: Missing features: {missing}")

# Use specific installation
agent = BlenderAgent(blender_path=str(best.path))
```

---

## 🔗 MaySkull LLM Integration

### Command Translation Layer

```python
class MaySkullBlenderAdapter:
    """Adapter for MaySkull LLM to Blender Agent"""
    
    def __init__(self):
        self.agent = BlenderAgent()
        self.agent.initialize()
    
    def translate_intent(self, mayskull_intent: Dict) -> List[CommandEnvelope]:
        """
        Translate MaySkull intent to Blender commands.
        
        Example MaySkull intent:
        {
            "intent": "generate_game_sprite",
            "object": "character_model.fbx",
            "style": "pixel_art",
            "angles": 8,
            "frames": 4
        }
        """
        commands = []
        
        # 1. Setup scene
        commands.append(CommandEnvelope(
            command="create_scene",
            module="scene",
            params={"name": "sprite_generation", "clear_existing": True}
        ))
        
        # 2. Import asset
        commands.append(CommandEnvelope(
            command="import_model",
            module="asset_import",
            params={"file_path": mayskull_intent["object"]}
        ))
        
        # 3. Apply style
        if mayskull_intent.get("style") == "pixel_art":
            commands.append(CommandEnvelope(
                command="setup_pixel_scene",
                module="pixel_shader",
                params={"resolution": [64, 64], "scale_factor": 1}
            ))
        
        # 4. Setup cameras
        commands.append(CommandEnvelope(
            command="create_camera_array",
            module="camera_array",
            params={
                "preset": f"SPRITE_{mayskull_intent['angles']}",
                "target": "character_model"
            }
        ))
        
        # 5. Generate output
        commands.append(CommandEnvelope(
            command="generate_sprite_sheet",
            module="dataset_capture",
            params={
                "object_name": "character_model",
                "output_path": "./output/sprite_sheet.png",
                "angles": mayskull_intent["angles"],
                "frames_per_angle": mayskull_intent["frames"],
                "cell_size": [64, 64]
            }
        ))
        
        return commands
    
    def execute_intent(self, mayskull_intent: Dict) -> Dict:
        """Execute a MaySkull intent"""
        commands = self.translate_intent(mayskull_intent)
        results = self.agent.execute_batch(commands)
        
        return {
            "success": all(r.success for r in results),
            "artifacts": [r.artifacts for r in results if r.artifacts],
            "errors": [r.error for r in results if not r.success]
        }
```

### Usage with MaySkull

```python
# Initialize adapter
adapter = MaySkullBlenderAdapter()

# MaySkull sends intent
mayskull_request = {
    "intent": "generate_game_sprite",
    "object": "./assets/character.fbx",
    "style": "pixel_art",
    "angles": 8,
    "frames": 4
}

# Execute via adapter
result = adapter.execute_intent(mayskull_request)

if result["success"]:
    print(f"Generated artifacts: {result['artifacts']}")
else:
    print(f"Errors: {result['errors']}")
```

---

## 📊 Monitoring & Observability

### Performance Metrics

```python
from blender_agent.core.logger import get_logger

logger = get_logger()

# Start operation
logger.log_command_start("render_scene", "render", params={...})

# ... execute work ...

# End operation
logger.log_command_end(success=True, result={...})

# Get metrics summary
metrics = logger.get_metrics_summary()

for operation, stats in metrics.items():
    print(f"{operation}:")
    print(f"  Count: {stats['count']}")
    print(f"  Avg:   {stats['avg']:.3f}s")
    print(f"  Min:   {stats['min']:.3f}s")
    print(f"  Max:   {stats['max']:.3f}s")
```

### Health Checks

```python
def health_check() -> Dict:
    """System health check"""
    try:
        agent = BlenderAgent()
        result = agent.initialize()
        agent.shutdown()
        
        return {
            "status": "healthy" if result.success else "degraded",
            "blender_available": result.success,
            "version": agent.blender_version if hasattr(agent, 'blender_version') else "unknown"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
```

---

## 🔒 Security Considerations

### Sandboxing

```python
# Run Blender in isolated environment
agent = BlenderAgent(
    work_dir="/tmp/isolated_blender_workspace",
    blender_path="/usr/bin/blender"  # System-controlled path
)

# Validate all file paths before use
def safe_execute(command: CommandEnvelope):
    # Validate paths are within allowed directories
    if "file_path" in command.params:
        path = Path(command.params["file_path"])
        if not path.resolve().is_relative_to(ALLOWED_BASE_DIR):
            raise SecurityError("Path outside allowed directory")
    
    return agent.execute(command)
```

---

## 📝 Best Practices

1. **Always call `initialize()` before `execute()`**
2. **Always call `shutdown()` when done**
3. **Use batch execution for related operations**
4. **Enable logging in production**
5. **Implement error handling and recovery**
6. **Cache expensive operations**
7. **Monitor performance metrics**
8. **Validate scenes before rendering**
9. **Use state management for reproducibility**
10. **Keep Blender installations up to date**

---

## 🐛 Troubleshooting

### Common Issues

**Issue**: `BlenderNotFoundError`
```python
# Solution: Specify path explicitly
agent = BlenderAgent(blender_path="C:\\Program Files\\Blender Foundation\\Blender 4.0\\blender.exe")
```

**Issue**: Render output is black
```python
# Solution: Validate scene first
agent.execute(CommandEnvelope(command="validate_scene", module="validation", params={}))
```

**Issue**: Out of memory
```python
# Solution: Use cache and batch smaller sets
cache = CacheManager(max_memory_size=50 * 1024 * 1024)  # Reduce to 50MB
```

---

## 📚 Additional Resources

- [README.md](README.md) - Main documentation
- [examples/](examples/) - Example workflows
- [BUILD_COMPLETE.py](BUILD_COMPLETE.py) - Verification script

---

## 💡 Support

For issues or questions:
1. Check verification: `python BUILD_COMPLETE.py`
2. Review logs in `./logs/`
3. Validate configuration
4. Check Blender installation
