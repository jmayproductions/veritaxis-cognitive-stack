"""Sprite Animation Compiler - generates optimized spritesheets."""

from typing import Dict, List, Any, Optional


class SpriteAnimationCompiler:
    """Generates optimized spritesheets from animation data."""
    
    def compile(
        self,
        animations: Dict[str, Any],
        palette: Optional[Dict[str, Any]] = None,
        sprite_size: int = 64
    ) -> Dict[str, Any]:
        """
        Compile animations into spritesheet layout.
        
        Args:
            animations: Animation data
            palette: Color palette
            sprite_size: Sprite dimensions (square)
            
        Returns:
            Spritesheet layout and metadata
        """
        sprites = []
        current_x = 0
        current_y = 0
        max_width = 1024  # Max spritesheet width
        
        for anim_name, anim_data in animations.items():
            frame_count = anim_data.get('frame_count', 10)
            
            for frame in range(frame_count):
                # Pack sprites left to right, then down
                if current_x + sprite_size > max_width:
                    current_x = 0
                    current_y += sprite_size
                
                sprites.append({
                    'animation': anim_name,
                    'frame': frame,
                    'x': current_x,
                    'y': current_y,
                    'width': sprite_size,
                    'height': sprite_size
                })
                
                current_x += sprite_size
        
        # Calculate final dimensions
        sheet_width = max_width
        sheet_height = current_y + sprite_size
        
        return {
            'width': sheet_width,
            'height': sheet_height,
            'sprite_width': sprite_size,
            'sprite_height': sprite_size,
            'sprites': sprites,
            'palette': palette,
            'total_sprites': len(sprites)
        }
    
    def generate_atlas(
        self,
        spritesheet_data: Dict[str, Any]
    ) -> str:
        """Generate texture atlas metadata (JSON format)."""
        import json
        
        atlas = {
            'meta': {
                'image': 'spritesheet.png',
                'size': {
                    'w': spritesheet_data['width'],
                    'h': spritesheet_data['height']
                },
                'scale': 1
            },
            'frames': {}
        }
        
        for sprite in spritesheet_data['sprites']:
            frame_name = f"{sprite['animation']}_{sprite['frame']:03d}.png"
            atlas['frames'][frame_name] = {
                'frame': {
                    'x': sprite['x'],
                    'y': sprite['y'],
                    'w': sprite['width'],
                    'h': sprite['height']
                },
                'rotated': False,
                'trimmed': False
            }
        
        return json.dumps(atlas, indent=2)
