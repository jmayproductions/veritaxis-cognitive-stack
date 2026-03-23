#!/usr/bin/env python3
"""
PixelLoop Character Input System Launcher

Simple launcher to start the complete character input and processing system.
Provides both web interface and command-line options.
"""

import sys
import asyncio
import argparse
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def print_banner():
    """Print PixelLoop banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║      🎮 PIXELLOOP CHARACTER INPUT SYSTEM 🎮             ║
    ║                                                           ║
    ║   Transform any character into game-ready sprite          ║
    ║   animations with authentic behavioral patterns           ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """Check if required dependencies are available"""
    try:
        import torch
        import diffusers
        import PIL
        import flask
        logger.info("✅ All core dependencies available")
        return True
    except ImportError as e:
        logger.error(f"❌ Missing dependency: {e}")
        print("\n📦 Install missing dependencies:")
        print("pip install torch torchvision diffusers pillow flask")
        return False

def check_lora_models():
    """Check if LoRA models are available"""
    lora_path = Path("S:/dev/pixelloop/models/loras")
    if not lora_path.exists():
        logger.warning("⚠️ LoRA models directory not found")
        return False
    
    lora_files = list(lora_path.glob("*.safetensors"))
    logger.info(f"📂 Found {len(lora_files)} LoRA models")
    
    for lora_file in lora_files:
        logger.info(f"   - {lora_file.name}")
    
    return len(lora_files) > 0

def start_web_interface():
    """Start the web interface"""
    try:
        from character_input_web import app
        print("\n🌐 Starting PixelLoop Web Interface...")
        print("📱 Open your browser to: http://localhost:5000")
        print("⏹️  Press Ctrl+C to stop")
        app.run(debug=False, host='0.0.0.0', port=5000)
    except ImportError:
        logger.error("❌ Web interface not available. Check character_input_web.py")
    except KeyboardInterrupt:
        print("\n👋 Web interface stopped")

async def process_single_character(image_path: str, 
                                 character_name: str = None,
                                 style: str = 'retro',
                                 archetype: str = None,
                                 output_engines: list = None):
    """Process a single character through the pipeline"""
    try:
        from character_input_pipeline import CharacterInputPipeline, CharacterInput
        from game_asset_exporter import ExportManager
        
        # Validate input
        if not Path(image_path).exists():
            logger.error(f"❌ Image not found: {image_path}")
            return
        
        # Create character input
        character_name = character_name or Path(image_path).stem
        character_input = CharacterInput(
            image_path=image_path,
            character_name=character_name,
            source_type="cli_input",
            style_preference=style,
            archetype=archetype
        )
        
        print(f"\n🎮 Processing character: {character_name}")
        print(f"📁 Input: {image_path}")
        print(f"🎨 Style: {style}")
        print(f"🏃 Archetype: {archetype or 'auto-detect'}")
        
        # Process character
        pipeline = CharacterInputPipeline()
        assets = await pipeline.process_character(character_input)
        
        print(f"✅ Character processing complete!")
        print(f"📦 Generated {len(assets.sprite_sheets)} animations")
        
        # Export assets
        if output_engines:
            print(f"\n📤 Exporting for engines: {', '.join(output_engines)}")
            export_manager = ExportManager()
            package_path = export_manager.export_generated_character(
                character_name, assets, output_engines
            )
            print(f"📁 Export package: {package_path}")
        
        return assets
        
    except Exception as e:
        logger.error(f"❌ Character processing failed: {e}")
        return None

def list_examples():
    """List example commands"""
    examples = """
🎯 EXAMPLE COMMANDS:

1. Start Web Interface (Recommended):
   python pixelloop_launcher.py --web

2. Process Single Character:
   python pixelloop_launcher.py --image character.png --name "MyHero" --style retro

3. Process with Specific Archetype:
   python pixelloop_launcher.py --image warrior.png --archetype fighter --style snes

4. Export for Specific Engines:
   python pixelloop_launcher.py --image mage.png --engines unity godot phaser

5. Check System Status:
   python pixelloop_launcher.py --status

📁 SUPPORTED IMAGE FORMATS:
   PNG, JPG, JPEG, GIF, BMP, WEBP

🎨 AVAILABLE STYLES:
   - retro: Classic 8-bit pixel art
   - snes: 16-bit SNES style
   - genesis: Sega Genesis style  
   - modern_pixel: Modern indie pixel art

🏃 CHARACTER ARCHETYPES:
   - platformer: Mario-style jumping characters
   - fighter: Street Fighter-style combat characters
   - rpg: Final Fantasy-style adventure characters
   - shooter: Contra-style action characters

🎮 SUPPORTED GAME ENGINES:
   - unity: Unity 2D sprites and animations
   - godot: Godot SpriteFrames and scenes
   - phaser: Phaser.js texture atlases
   - construct3: Construct 3 sprite strips
   - gamemaker: GameMaker Studio sprites
   - unreal: Unreal Paper2D assets
   - defold: Defold texture atlases
   - web: CSS sprites and HTML demos
"""
    print(examples)

def show_status():
    """Show system status"""
    print("\n🔍 PIXELLOOP SYSTEM STATUS")
    print("=" * 50)
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    # Check LoRA models
    loras_ok = check_lora_models()
    
    # Check workspace structure
    workspace = Path("S:/dev/pixelloop")
    if workspace.exists():
        print(f"✅ Workspace found: {workspace}")
        
        # Check key directories
        key_dirs = [
            "rag_pipeline/raw_sprites",
            "rag_pipeline/raw_rom", 
            "models/loras",
            "datasets"
        ]
        
        for dir_path in key_dirs:
            full_path = workspace / dir_path
            if full_path.exists():
                print(f"   ✅ {dir_path}")
            else:
                print(f"   ❌ {dir_path}")
    else:
        print(f"❌ Workspace not found: {workspace}")
    
    # Overall status
    print("\n📊 OVERALL STATUS:")
    if deps_ok and loras_ok:
        print("🟢 System ready for character processing!")
    elif deps_ok:
        print("🟡 System partially ready (missing LoRA models)")
    else:
        print("🔴 System not ready (missing dependencies)")

def main():
    """Main launcher function"""
    parser = argparse.ArgumentParser(
        description="PixelLoop Character Input System",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Mode selection
    parser.add_argument('--web', action='store_true', 
                       help='Start web interface (recommended)')
    parser.add_argument('--cli', action='store_true',
                       help='Use command line interface')
    parser.add_argument('--status', action='store_true',
                       help='Show system status')
    parser.add_argument('--examples', action='store_true',
                       help='Show example commands')
    
    # Character processing options
    parser.add_argument('--image', type=str,
                       help='Path to character image')
    parser.add_argument('--name', type=str,
                       help='Character name')
    parser.add_argument('--style', type=str, default='retro',
                       choices=['retro', 'snes', 'genesis', 'modern_pixel'],
                       help='Art style preference')
    parser.add_argument('--archetype', type=str,
                       choices=['platformer', 'fighter', 'rpg', 'shooter'],
                       help='Character archetype')
    parser.add_argument('--engines', nargs='+', 
                       choices=['unity', 'godot', 'phaser', 'construct3', 
                               'gamemaker', 'unreal', 'defold', 'web'],
                       help='Target game engines for export')
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Handle different modes
    if args.status:
        show_status()
        
    elif args.examples:
        list_examples()
        
    elif args.web or not any([args.cli, args.image]):
        # Default to web interface if no other mode specified
        show_status()
        print("\n🚀 Starting web interface...")
        start_web_interface()
        
    elif args.image:
        # CLI character processing
        if not check_dependencies():
            return
            
        print(f"\n🎮 CLI Mode: Processing {args.image}")
        
        # Run character processing
        try:
            assets = asyncio.run(process_single_character(
                args.image,
                args.name,
                args.style,
                args.archetype,
                args.engines
            ))
            
            if assets:
                print("\n🎉 SUCCESS! Character processing complete.")
                print(f"📁 Assets generated in: {Path(assets.sprite_sheets[list(assets.sprite_sheets.keys())[0]]).parent}")
            else:
                print("\n❌ Character processing failed.")
                
        except KeyboardInterrupt:
            print("\n⏹️ Processing cancelled by user")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
    
    else:
        # Show help if no clear mode selected
        parser.print_help()
        print("\n💡 TIP: Run with --web for the easiest experience!")

if __name__ == "__main__":
    main()