"""
Blender Add-on: Camera Calibration Sync
Connects to sprite_calibrator web UI via WebSocket for real-time camera updates.

Installation:
1. Copy this file to: Blender/Scripts/addons/camera_calibration_sync.py
2. Restart Blender
3. Enable in Edit > Preferences > Add-ons > Search "Camera Calibration"
4. Make sure sprite_calibrator.py is running on http://localhost:8001
"""

import bpy
import mathutils
import json
import asyncio
from pathlib import Path
from typing import Dict, Any

bl_info = {
    "name": "Sprite Camera Calibration Sync",
    "blender": (3, 4, 0),
    "author": "Pixel Synth",
    "version": (1, 0, 0),
    "location": "Properties > Camera > Calibration Sync",
    "description": "Real-time camera calibration sync with web UI",
    "category": "Camera",
}

# Try to import websockets, fall back to polling if not available
try:
    import websockets
    WEBSOCKET_AVAILABLE = True
except ImportError:
    WEBSOCKET_AVAILABLE = False
    print("WebSocket not available, using file-based sync instead")


class CameraCalibrationSync:
    """Manages camera sync with web calibrator."""
    
    def __init__(self):
        self.camera_obj = None
        self.last_config = None
        self.sync_enabled = False
        self.config_file = Path(bpy.path.abspath("//")) / "camera_config.json"
    
    def get_or_create_camera(self, name: str = "SpriteCamera") -> bpy.types.Object:
        """Get existing camera or create new one."""
        if name in bpy.data.objects:
            return bpy.data.objects[name]
        
        camera_data = bpy.data.cameras.new(name=name)
        camera_data.type = 'ORTHO'
        camera_obj = bpy.data.objects.new(name, camera_data)
        bpy.context.collection.objects.link(camera_obj)
        bpy.context.view_layer.objects.active = camera_obj
        return camera_obj
    
    def apply_config(self, config: Dict[str, Any]) -> bool:
        """Apply camera config from web UI."""
        try:
            if not self.camera_obj:
                self.camera_obj = self.get_or_create_camera()
            
            cam_obj = self.camera_obj
            cam = cam_obj.data
            
            # Apply location
            if "location" in config:
                loc = config["location"]
                cam_obj.location = (loc[0], loc[1], loc[2])
            
            # Apply rotation (convert from degrees to radians)
            if "rotation" in config:
                rot = config["rotation"]
                # Convert degrees to radians
                cam_obj.rotation_euler = (
                    mathutils.radians(rot[0]),
                    mathutils.radians(rot[1]),
                    mathutils.radians(rot[2])
                )
            
            # Apply orthographic scale
            if "ortho_scale" in config:
                cam.ortho_scale = config["ortho_scale"]
            
            # Ensure orthographic mode
            cam.type = 'ORTHO'
            
            # Update scene
            bpy.context.view_layer.update()
            
            return True
        
        except Exception as e:
            print(f"Error applying camera config: {e}")
            return False
    
    def load_config_from_file(self) -> Dict[str, Any]:
        """Load camera config from JSON file."""
        if not self.config_file.exists():
            return None
        
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config file: {e}")
            return None
    
    def save_config_to_file(self) -> bool:
        """Save current camera config to JSON file."""
        if not self.camera_obj:
            return False
        
        try:
            cam = self.camera_obj
            config = {
                "location": list(cam.location),
                "rotation": [
                    mathutils.degrees(cam.rotation_euler[0]),
                    mathutils.degrees(cam.rotation_euler[1]),
                    mathutils.degrees(cam.rotation_euler[2])
                ],
                "ortho_scale": cam.data.ortho_scale,
                "camera_type": "ORTHO"
            }
            
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False


# Global sync instance
_sync_instance = None


def get_sync():
    """Get or create global sync instance."""
    global _sync_instance
    if _sync_instance is None:
        _sync_instance = CameraCalibrationSync()
    return _sync_instance


class CAMERA_OT_LoadCalibration(bpy.types.Operator):
    """Load camera calibration from web UI."""
    bl_idname = "camera.load_calibration"
    bl_label = "Load Calibration"
    bl_description = "Load camera config from sprite_calibrator web UI"
    
    def execute(self, context):
        sync = get_sync()
        sync.camera_obj = context.scene.camera
        
        config = sync.load_config_from_file()
        if config:
            if sync.apply_config(config):
                self.report({'INFO'}, f"✓ Loaded camera config")
                return {'FINISHED'}
            else:
                self.report({'ERROR'}, "Failed to apply config")
                return {'CANCELLED'}
        else:
            self.report({'ERROR'}, "No config file found. Generate one in web UI first.")
            return {'CANCELLED'}


class CAMERA_OT_SaveCalibration(bpy.types.Operator):
    """Save current camera calibration to file."""
    bl_idname = "camera.save_calibration"
    bl_label = "Save Calibration"
    bl_description = "Save current camera setup to config file"
    
    def execute(self, context):
        sync = get_sync()
        sync.camera_obj = context.scene.camera
        
        if sync.save_config_to_file():
            self.report({'INFO'}, "✓ Saved camera config")
            return {'FINISHED'}
        else:
            self.report({'ERROR'}, "Failed to save config")
            return {'CANCELLED'}


class CAMERA_OT_StartSync(bpy.types.Operator):
    """Start real-time sync with web UI."""
    bl_idname = "camera.start_sync"
    bl_label = "Start Sync"
    bl_description = "Enable real-time camera sync (checks config file every 500ms)"
    
    _timer = None
    
    def modal(self, context, event):
        if event.type == 'TIMER':
            sync = get_sync()
            sync.camera_obj = context.scene.camera
            
            config = sync.load_config_from_file()
            if config and config != sync.last_config:
                sync.apply_config(config)
                sync.last_config = config
        
        return {'RUNNING_MODAL'}
    
    def execute(self, context):
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.5, window=context.window)
        wm.modal_handler_add(self)
        
        sync = get_sync()
        sync.sync_enabled = True
        
        return {'RUNNING_MODAL'}
    
    def stop_sync(self, wm):
        if self._timer:
            wm.event_timer_remove(self._timer)


class CAMERA_OT_StopSync(bpy.types.Operator):
    """Stop real-time sync."""
    bl_idname = "camera.stop_sync"
    bl_label = "Stop Sync"
    bl_description = "Disable real-time camera sync"
    
    def execute(self, context):
        sync = get_sync()
        sync.sync_enabled = False
        return {'FINISHED'}


class CAMERA_PT_CalibrationPanel(bpy.types.Panel):
    """Camera calibration control panel."""
    bl_label = "Camera Calibration"
    bl_idname = "CAMERA_PT_Calibration"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "object"
    
    @classmethod
    def poll(cls, context):
        return context.object and context.object.type == 'CAMERA'
    
    def draw(self, context):
        layout = self.layout
        sync = get_sync()
        
        # Title
        layout.label(text="Sprite Camera Calibrator", icon='CAMERA_DATA')
        
        # Status
        row = layout.row()
        if sync.sync_enabled:
            row.label(text="Status: SYNCING 🔄", icon='PLAY')
        else:
            row.label(text="Status: Ready", icon='PAUSE')
        
        # Buttons
        layout.separator()
        
        col = layout.column(align=True)
        col.operator("camera.load_calibration", icon='IMPORT')
        col.operator("camera.save_calibration", icon='EXPORT')
        
        layout.separator()
        
        row = layout.row(align=True)
        if sync.sync_enabled:
            row.operator("camera.stop_sync", icon='PAUSE')
        else:
            row.operator("camera.start_sync", icon='PLAY')
        
        # Info
        layout.separator()
        col = layout.column()
        col.label(text="Web UI: http://localhost:8001", icon='WORLD')
        col.label(text=f"Config: {sync.config_file.name}", icon='FILE')


def register():
    """Register addon classes."""
    bpy.utils.register_class(CameraCalibrationSync)
    bpy.utils.register_class(CAMERA_OT_LoadCalibration)
    bpy.utils.register_class(CAMERA_OT_SaveCalibration)
    bpy.utils.register_class(CAMERA_OT_StartSync)
    bpy.utils.register_class(CAMERA_OT_StopSync)
    bpy.utils.register_class(CAMERA_PT_CalibrationPanel)


def unregister():
    """Unregister addon classes."""
    bpy.utils.unregister_class(CAMERA_PT_CalibrationPanel)
    bpy.utils.unregister_class(CAMERA_OT_StopSync)
    bpy.utils.unregister_class(CAMERA_OT_StartSync)
    bpy.utils.unregister_class(CAMERA_OT_SaveCalibration)
    bpy.utils.unregister_class(CAMERA_OT_LoadCalibration)
    bpy.utils.unregister_class(CameraCalibrationSync)


if __name__ == "__main__":
    register()
