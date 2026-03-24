"""
MaySkull LLM Stack Integration Example
Demonstrates how to use all components together
"""
from pathlib import Path
import asyncio
from PIL import Image
import torchaudio

# Import MaySkull LLM Stack
import sys
sys.path.append(str(Path(__file__).parent))

from skull_orchestrator import SkullOrchestrator


async def demo_multimodal_inference():
    """
    Demo: Multimodal inference using SkullOrchestrator
    """
    print("🎛️ MaySkull Multimodal Inference Demo")
    print("=" * 60)
    
    # Initialize orchestrator
    orchestrator = SkullOrchestrator()
    print("\n✅ Orchestrator initialized")
    
    # List available models
    print("\n📋 Available Models:")
    orchestrator.list_models()
    
    # Example 1: Image Captioning
    print("\n" + "=" * 60)
    print("Example 1: Image Captioning")
    print("=" * 60)
    
    try:
        # Load sample image
        image_path = Path(__file__).parent.parent.parent / ".data" / "test_samples" / "test_scene.jpg"
        
        if not image_path.exists():
            print("⚠️  Creating test image...")
            image_path.parent.mkdir(parents=True, exist_ok=True)
            img = Image.new('RGB', (512, 512), color='skyblue')
            img.save(image_path)
        
        image = Image.open(image_path)
        print(f"📸 Processing image: {image_path.name}")
        
        caption = orchestrator.route("image_caption", image)
        print(f"💬 Caption: {caption}")
        
    except Exception as e:
        print(f"❌ Image captioning failed: {e}")
    
    # Example 2: Audio Classification
    print("\n" + "=" * 60)
    print("Example 2: Audio Genre Classification")
    print("=" * 60)
    
    try:
        # Load sample audio
        audio_path = Path(__file__).parent.parent.parent / ".data" / "test_samples" / "test_sample.wav"
        
        if not audio_path.exists():
            print("⚠️  Creating test audio...")
            audio_path.parent.mkdir(parents=True, exist_ok=True)
            # Generate 2 seconds of audio
            waveform = torchaudio.functional.generate_tone(440, 16000, duration=2)
            torchaudio.save(audio_path, waveform.unsqueeze(0), 16000)
        
        waveform, sr = torchaudio.load(audio_path)
        print(f"🎵 Processing audio: {audio_path.name}")
        
        genre = orchestrator.route("audio_classify", waveform.squeeze().numpy())
        print(f"🎼 Genre: {genre}")
        
    except Exception as e:
        print(f"❌ Audio classification failed: {e}")
    
    # Example 3: Combined multimodal label
    print("\n" + "=" * 60)
    print("Example 3: Multimodal Label Block")
    print("=" * 60)
    
    try:
        label_block = f"{genre} · {caption}"
        print(f"🏷️  Label: {label_block}")
    except:
        print("⚠️  Could not create combined label")
    
    print("\n" + "=" * 60)
    print("✅ Demo complete!")
    print("=" * 60)


async def demo_api_client():
    """
    Demo: Using MaySkull APIs directly
    """
    import requests
    from io import BytesIO
    
    print("\n🌐 MaySkull API Client Demo")
    print("=" * 60)
    
    # Check API status
    try:
        response = requests.get("http://localhost:8010/ping", timeout=5)
        if response.status_code == 200:
            print("✅ MixBot API is online")
        else:
            print("⚠️  MixBot API not responding")
            return
    except Exception as e:
        print(f"❌ MixBot API not available: {e}")
        print("   Start with: python multimodal_mixbot.py")
        return
    
    # Test caption endpoint
    print("\n📸 Testing caption endpoint...")
    try:
        # Create test image
        img = Image.new('RGB', (256, 256), color='red')
        img_bytes = BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        response = requests.post(
            "http://localhost:8010/caption",
            files={"image": ("test.jpg", img_bytes, "image/jpeg")}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"💬 Caption: {result.get('caption', 'N/A')}")
        else:
            print(f"⚠️  Request failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Caption request failed: {e}")
    
    # Check metrics
    print("\n📊 System metrics...")
    try:
        response = requests.get("http://localhost:8020/metrics", timeout=5)
        if response.status_code == 200:
            metrics = response.json()
            print(f"  CPU: {metrics.get('cpu_percent', 0)}%")
            print(f"  RAM: {metrics.get('ram_used_mb', 0)} MB / {metrics.get('ram_total_mb', 0)} MB")
            if metrics.get('gpu_vram_used_mb'):
                print(f"  GPU: {metrics['gpu_vram_used_mb']} MB / {metrics['gpu_vram_total_mb']} MB")
        else:
            print("⚠️  Monitor API not responding")
    except Exception as e:
        print(f"⚠️  Monitor API not available: {e}")
    
    print("\n✅ API demo complete!")


def demo_model_registry():
    """
    Demo: Working with model registry
    """
    import json
    
    print("\n📋 Model Registry Demo")
    print("=" * 60)
    
    registry_path = Path(__file__).parent / "model_registry.json"
    
    if not registry_path.exists():
        print("❌ Model registry not found")
        return
    
    with open(registry_path) as f:
        registry = json.load(f)
    
    print(f"\n📦 Registered Models: {len(registry)}\n")
    
    for name, config in registry.items():
        print(f"  • {name}")
        print(f"    Type: {config.get('type', 'N/A')}")
        print(f"    Framework: {config.get('framework', 'N/A')}")
        print(f"    Description: {config.get('description', 'N/A')}")
        print()
    
    print("✅ Registry demo complete!")


async def main():
    """Run all demos"""
    print("\n" + "=" * 70)
    print("  🧠 MAYSKULL LLM STACK - INTEGRATION DEMO")
    print("=" * 70)
    
    # Demo 1: Model Registry
    demo_model_registry()
    
    # Demo 2: Orchestrator (requires models downloaded)
    print("\n" + "=" * 70)
    try:
        await demo_multimodal_inference()
    except Exception as e:
        print(f"\n⚠️  Orchestrator demo skipped: {e}")
        print("   Download models first or skip model loading")
    
    # Demo 3: API Client (requires running services)
    print("\n" + "=" * 70)
    try:
        await demo_api_client()
    except Exception as e:
        print(f"\n⚠️  API demo skipped: {e}")
    
    print("\n" + "=" * 70)
    print("  🎉 ALL DEMOS COMPLETE")
    print("=" * 70)
    print("\n💡 Next steps:")
    print("   1. Start services: ./jam_mode.bat")
    print("   2. Open UI: http://localhost:8010")
    print("   3. Run benchmarks: python llm_agent_testbench.py")
    print()


if __name__ == "__main__":
    asyncio.run(main())
