"""
MaySkull LLM Stack Test Bench
Performance benchmarking for local models and inference endpoints
"""
import time
import torch
import json
from pathlib import Path
from typing import Dict, Any
import csv
from datetime import datetime

try:
    from transformers import (
        LlavaProcessor, LlavaForConditionalGeneration,
        Wav2Vec2Processor, Wav2Vec2Model
    )
    from peft import PeftModel
    from PIL import Image
    import torchaudio
    import requests
except ImportError as e:
    print(f"❌ Missing dependencies: {e}")
    exit(1)

MAYSKULL_ROOT = Path(__file__).parent.parent.parent
REGISTRY_PATH = MAYSKULL_ROOT / "scripts" / "llm_stack" / "model_registry.json"
LOG_DIR = MAYSKULL_ROOT / "scripts" / "llm_stack" / "logs"
BENCHMARK_LOG = LOG_DIR / "agent_bench.csv"
TEST_SAMPLES_DIR = MAYSKULL_ROOT / ".data" / "test_samples"

# Load registry
with open(REGISTRY_PATH) as f:
    REGISTRY = json.load(f)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print(f"🧪 MaySkull LLM Agent Test Bench")
print(f"⚡ Device: {DEVICE}")
print(f"📊 Log: {BENCHMARK_LOG}")
print()


def ensure_test_samples():
    """Ensure test sample directory exists"""
    TEST_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def log_result(row: Dict[str, Any]):
    """Append benchmark result to CSV"""
    write_header = not BENCHMARK_LOG.exists()
    
    with open(BENCHMARK_LOG, "a", newline="") as f:
        if write_header:
            fieldnames = ["timestamp", "model", "task", "latency_sec", "tokens_out", "prediction", "status"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
        
        # Ensure all fields exist
        row.setdefault("timestamp", datetime.now().isoformat())
        row.setdefault("tokens_out", "")
        row.setdefault("prediction", "")
        row.setdefault("status", "success")
        
        writer = csv.DictWriter(f, fieldnames=row.keys())
        writer.writerow(row)


def benchmark_llava():
    """Benchmark LLaVA image captioning"""
    print("📸 Benchmarking LLaVA captioner...")
    
    cfg = REGISTRY["llava_captioner"]
    
    try:
        proc = LlavaProcessor.from_pretrained(cfg["model_path"])
        model = LlavaForConditionalGeneration.from_pretrained(
            cfg["model_path"]
        ).to(DEVICE).eval()
        
        # Create dummy image if test sample doesn't exist
        test_image_path = TEST_SAMPLES_DIR / "test_scene.jpg"
        if not test_image_path.exists():
            # Create a simple test image
            from PIL import Image
            img = Image.new('RGB', (224, 224), color='blue')
            img.save(test_image_path)
        
        image = Image.open(test_image_path).convert("RGB")
        inputs = proc(images=image, text="Describe this image.", return_tensors="pt").to(DEVICE)
        
        # Warmup
        with torch.no_grad():
            _ = model.generate(**inputs, max_new_tokens=10)
        
        # Benchmark
        start = time.time()
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=60)
        latency = time.time() - start
        
        tokens = out.shape[-1]
        caption = proc.decode(out[0], skip_special_tokens=True)
        
        log_result({
            "model": "llava_captioner",
            "task": "image_caption",
            "latency_sec": f"{latency:.3f}",
            "tokens_out": tokens,
            "prediction": caption[:100]
        })
        
        print(f"  ✅ Latency: {latency:.3f}s | Tokens: {tokens}")
        return True
        
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        log_result({
            "model": "llava_captioner",
            "task": "image_caption",
            "latency_sec": "0",
            "status": f"error: {str(e)[:100]}"
        })
        return False


def benchmark_audio_genre():
    """Benchmark audio genre classifier"""
    print("🎵 Benchmarking audio classifier...")
    
    cfg = REGISTRY["audio_genre_lora"]
    
    try:
        proc = Wav2Vec2Processor.from_pretrained(cfg["base_model"])
        base = Wav2Vec2Model.from_pretrained(cfg["base_model"]).to(DEVICE)
        
        # Try to load trained model
        model_path = Path(cfg["model_path"])
        if model_path.exists():
            model = PeftModel.from_pretrained(base, str(model_path)).to(DEVICE).eval()
            
            checkpoint = torch.load(model_path, map_location=DEVICE)
            num_classes = len(cfg["labels"])
            clf = torch.nn.Linear(base.config.hidden_size, num_classes).to(DEVICE)
            clf.load_state_dict(checkpoint["classifier"])
            clf.eval()
            le = checkpoint["label_encoder"]
        else:
            print(f"  ⚠️  Model not trained yet, using base model")
            model = base
            clf = None
            le = None
        
        # Create test audio if doesn't exist
        test_audio_path = TEST_SAMPLES_DIR / "test_sample.wav"
        if not test_audio_path.exists():
            # Generate 1 second of random audio
            sample_rate = 16000
            waveform = torch.randn(1, sample_rate)
            torchaudio.save(test_audio_path, waveform, sample_rate)
        
        waveform, sr = torchaudio.load(test_audio_path)
        if sr != 16000:
            waveform = torchaudio.transforms.Resample(sr, 16000)(waveform)
        
        inputs = proc(
            waveform.squeeze().numpy(), 
            sampling_rate=16000, 
            return_tensors="pt"
        ).input_values.to(DEVICE)
        
        # Warmup
        with torch.no_grad():
            _ = model(inputs)
        
        # Benchmark
        start = time.time()
        with torch.no_grad():
            features = model(inputs).last_hidden_state.mean(dim=1)
            if clf is not None:
                logits = clf(features)
                pred = torch.argmax(logits, dim=1).cpu().item()
                genre = le.inverse_transform([pred])[0]
            else:
                genre = "untrained"
        latency = time.time() - start
        
        log_result({
            "model": "audio_genre_lora",
            "task": "audio_classify",
            "latency_sec": f"{latency:.3f}",
            "prediction": genre
        })
        
        print(f"  ✅ Latency: {latency:.3f}s | Genre: {genre}")
        return True
        
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        log_result({
            "model": "audio_genre_lora",
            "task": "audio_classify",
            "latency_sec": "0",
            "status": f"error: {str(e)[:100]}"
        })
        return False


def benchmark_api_endpoint(url: str, name: str):
    """Benchmark API endpoint response time"""
    print(f"🌐 Benchmarking {name} at {url}...")
    
    try:
        start = time.time()
        response = requests.get(url, timeout=10)
        latency = time.time() - start
        
        if response.status_code == 200:
            log_result({
                "model": name,
                "task": "api_health",
                "latency_sec": f"{latency:.3f}"
            })
            print(f"  ✅ Latency: {latency:.3f}s | Status: {response.status_code}")
            return True
        else:
            print(f"  ⚠️  Status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"  ❌ Not responding: {e}")
        return False


def benchmark_ollama_rag():
    """Benchmark Ollama RAG endpoint"""
    print("📚 Benchmarking Ollama RAG...")
    
    cfg = REGISTRY["ollama_llama2"]
    url = f"{cfg['endpoint']}/api/tags"
    
    try:
        # Check if Ollama is running
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            print(f"  ✅ Ollama online | Models: {len(models)}")
            
            # Simple generation benchmark
            gen_url = f"{cfg['endpoint']}/api/generate"
            payload = {
                "model": cfg["model"],
                "prompt": "Say 'Hello' in one word.",
                "stream": False
            }
            
            start = time.time()
            gen_response = requests.post(gen_url, json=payload, timeout=30)
            latency = time.time() - start
            
            if gen_response.status_code == 200:
                result = gen_response.json().get("response", "")
                log_result({
                    "model": "ollama_llama2",
                    "task": "text_generation",
                    "latency_sec": f"{latency:.3f}",
                    "prediction": result[:50]
                })
                print(f"  ✅ Generation latency: {latency:.3f}s")
                return True
        else:
            print(f"  ⚠️  Ollama not responding")
            return False
            
    except Exception as e:
        print(f"  ⚠️  Ollama not available: {e}")
        return False


def run_all_benchmarks():
    """Run complete benchmark suite"""
    ensure_test_samples()
    
    print("════════════════════════════════════════════════════════════════")
    print("  🧪 MAYSKULL LLM STACK - BENCHMARK SUITE")
    print("════════════════════════════════════════════════════════════════")
    print()
    
    results = {
        "LLaVA Captioner": benchmark_llava(),
        "Audio Classifier": benchmark_audio_genre(),
        "MixBot API": benchmark_api_endpoint("http://localhost:8010/ping", "mixbot_api"),
        "Monitor API": benchmark_api_endpoint("http://localhost:8020/ping", "monitor_api"),
        "Ollama RAG": benchmark_ollama_rag()
    }
    
    print()
    print("════════════════════════════════════════════════════════════════")
    print("  📊 BENCHMARK RESULTS")
    print("════════════════════════════════════════════════════════════════")
    print()
    
    for name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status}  {name}")
    
    print()
    print(f"📝 Detailed logs saved to: {BENCHMARK_LOG}")
    print()
    
    total = len(results)
    passed = sum(results.values())
    print(f"Summary: {passed}/{total} benchmarks passed")
    print()


if __name__ == "__main__":
    try:
        run_all_benchmarks()
    except KeyboardInterrupt:
        print("\n\n⚠️  Benchmark interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Benchmark suite failed: {e}")
        import traceback
        traceback.print_exc()
