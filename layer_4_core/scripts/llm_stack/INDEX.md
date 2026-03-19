# 🎛️ MaySkull LLM Stack - Complete Index

> **Quick navigation for the MaySkull local multimodal AI stack**

## 🚀 Getting Started

### First Time Setup
1. **Read This First**: [README.md](README.md) - Installation & quick start
2. **Launch Stack**: Run `jam_mode.bat` (Windows) or `jam_mode.sh` (Linux/Mac)
3. **Open UI**: http://localhost:8010 (auto-opens)
4. **Try Examples**: [examples/integration_demo.py](examples/integration_demo.py)

### Quick Links
- 📖 **User Guide**: [README.md](README.md)
- 🏗️ **Architecture**: [../../docs/FINAL_ROADMAP_MODULES.md](../../docs/FINAL_ROADMAP_MODULES.md)
- 🆕 **What's New**: [../../docs/LLM_STACK_UPDATE.md](../../docs/LLM_STACK_UPDATE.md)
- ✅ **Completion Report**: [../../docs/LLM_STACK_COMPLETE.md](../../docs/LLM_STACK_COMPLETE.md)

---

## 📂 Core Modules

### Inference & APIs
| File | Purpose | Port | Docs |
|------|---------|------|------|
| **multimodal_mixbot.py** | Image + audio inference API | 8010 | http://localhost:8010/docs |
| **monitor_api.py** | System metrics & health | 8020 | http://localhost:8020/metrics |
| **skull_orchestrator.py** | Task router & SDK | - | See [examples/](examples/) |

### Training & Setup
| File | Purpose | Usage |
|------|---------|-------|
| **audio_lora_train.py** | Train audio classifier | `python audio_lora_train.py` |
| **ollama_stack_bootstrap.ps1** | Install Ollama | Run as Administrator |
| **llm_agent_testbench.py** | Benchmark performance | `python llm_agent_testbench.py` |

### Configuration
| File | Purpose | Format |
|------|---------|--------|
| **model_registry.json** | Model configs | JSON |
| **agent_memory.json** | Inference logs | JSON (auto-updated) |
| **requirements.txt** | Python dependencies | pip |

### Launchers
| File | Platform | Usage |
|------|----------|-------|
| **jam_mode.bat** | Windows | Double-click or run in terminal |
| **jam_mode.sh** | Linux/Mac | `chmod +x jam_mode.sh && ./jam_mode.sh` |

### UI & Examples
| File | Purpose | Access |
|------|---------|--------|
| **frontend/mixbot_ui.html** | Web interface | http://localhost:8010 |
| **examples/integration_demo.py** | Code examples | `python examples/integration_demo.py` |

---

## 🎯 Common Tasks

### Start the Stack
```bash
# Windows
cd scripts/llm_stack
.\jam_mode.bat

# Linux/Mac
cd scripts/llm_stack
./jam_mode.sh
```

### Use Python SDK
```python
from skull_orchestrator import SkullOrchestrator
from PIL import Image
import torchaudio

router = SkullOrchestrator()

# Caption image
caption = router.route("image_caption", Image.open("photo.jpg"))

# Classify audio
waveform, _ = torchaudio.load("song.wav")
genre = router.route("audio_classify", waveform.squeeze().numpy())

# List models
router.list_models()
```

### Test APIs
```bash
# Health checks
curl http://localhost:8010/ping
curl http://localhost:8020/ping

# System metrics
curl http://localhost:8020/metrics

# Image caption
curl -X POST http://localhost:8010/caption -F "image=@photo.jpg"

# Audio classify
curl -X POST http://localhost:8010/classify -F "audio=@song.wav"

# Multimodal
curl -X POST http://localhost:8010/mixbot \
  -F "image=@photo.jpg" -F "audio=@song.wav"
```

### Train Custom Model
```bash
# 1. Organize data
mkdir -p ../../.data/audio_genres/jazz
mkdir -p ../../.data/audio_genres/rock
# ... add .wav files to each folder

# 2. Train
python audio_lora_train.py

# 3. Model saved to: ../../.data/models/audio_genre_lora.pt
```

### Run Benchmarks
```bash
python llm_agent_testbench.py
# Results in: logs/agent_bench.csv
```

### Setup Ollama (Optional)
```powershell
# Windows (Run as Admin)
.\ollama_stack_bootstrap.ps1

# Linux/Mac
curl -fsSL https://ollama.com/install.sh | sh
ollama serve &
ollama pull llama2
```

---

## 📚 Documentation

### Architecture & Design
- **[FINAL_ROADMAP_MODULES.md](../../docs/FINAL_ROADMAP_MODULES.md)** - Complete technical reference
  - All 13 modules explained
  - Code examples for each
  - Test plans & deployment
  - 1,500+ lines

### User Guides
- **[README.md](README.md)** - User guide & quick start
  - Installation instructions
  - Quick start commands
  - API documentation
  - Configuration guide
  - 300+ lines

### Code Examples
- **[integration_demo.py](examples/integration_demo.py)** - Working examples
  - Orchestrator usage
  - API client demos
  - Model registry examples
  - 200+ lines

### Release Notes
- **[LLM_STACK_UPDATE.md](../../docs/LLM_STACK_UPDATE.md)** - What's new in v1.0.0
  - Feature summary
  - Integration points
  - Quick start
  - 200+ lines

- **[LLM_STACK_COMPLETE.md](../../docs/LLM_STACK_COMPLETE.md)** - Completion report
  - Full deliverables list
  - Metrics & benchmarks
  - Testing checklist
  - 300+ lines

---

## 🔧 Configuration

### Model Registry (`model_registry.json`)
```json
{
  "model_name": {
    "type": "task_type",
    "framework": "pytorch|transformers|ollama",
    "model_path": "path/to/model",
    "device": "auto|cuda|cpu",
    "description": "Model description"
  }
}
```

### Environment Variables
```bash
# Optional overrides
export MAYSKULL_DEVICE=cuda          # Force CUDA
export MAYSKULL_MODEL_PATH=/custom   # Custom model directory
export MAYSKULL_LOG_LEVEL=DEBUG      # Verbose logging
```

---

## 🧪 Testing & Debugging

### Check Service Status
```bash
# Check if APIs are running
curl http://localhost:8010/ping  # MixBot
curl http://localhost:8020/ping  # Monitor

# View metrics
curl http://localhost:8020/metrics | python -m json.tool

# Check Ollama
curl http://localhost:11434/api/tags
```

### View Logs
```bash
# Service logs (auto-created when using jam_mode)
cat logs/mixbot.log
cat logs/monitor.log
cat logs/ollama.log

# Benchmark results
cat logs/agent_bench.csv
```

### Debug Common Issues
```bash
# 1. Port already in use
netstat -ano | findstr :8010  # Windows
lsof -i :8010                 # Linux/Mac

# 2. CUDA out of memory
# Edit model_registry.json, set "device": "cpu"

# 3. Model not found
# Download models first or skip model loading

# 4. API not responding
# Check if services started: ps aux | grep python
```

---

## 📊 Performance

### Expected Metrics (RTX 3060 12GB)
- **Image Caption**: 2-3 seconds
- **Audio Classify**: ~1 second
- **API Overhead**: <100ms
- **VRAM Usage**: 6-8GB (all models)
- **RAM Usage**: 4-6GB

### Optimization Tips
1. **Reduce VRAM**: Use CPU mode for some models
2. **Batch Processing**: Group similar requests
3. **Model Caching**: Keep models loaded between requests
4. **Quantization**: Use int8 models (future)

---

## 🤝 Integration with MaySkull Core

### With Agents
```python
from mayskull.agents import Agent
from scripts.llm_stack.skull_orchestrator import SkullOrchestrator

class VisionAgent(Agent):
    def __init__(self):
        super().__init__()
        self.llm = SkullOrchestrator()
    
    async def analyze_image(self, image):
        return self.llm.route("image_caption", image)
```

### With Memory Systems
```python
from mayskull.memory import EpisodicMemory
import json

# Load inference history
with open("scripts/llm_stack/agent_memory.json") as f:
    history = json.load(f)

# Index in MaySkull memory
memory = EpisodicMemory()
for run in history["runs"]:
    memory.store(run)
```

### With Observability
```python
from mayskull.observability import MetricsCollector
import requests

# Pull LLM stack metrics
collector = MetricsCollector()
metrics = requests.get("http://localhost:8020/metrics").json()
collector.record(metrics)
```

---

## 🛑 Stopping Services

### Windows
```powershell
# Close terminal windows opened by jam_mode.bat
# Or force kill:
taskkill /F /FI "WINDOWTITLE eq MaySkull*"
```

### Linux/Mac
```bash
# Kill specific services
pkill -f multimodal_mixbot.py
pkill -f monitor_api.py
pkill -f "ollama serve"

# Or kill all Python in llm_stack
pkill -f "scripts/llm_stack"
```

---

## 🔗 External Links

- **LLaVA Model**: https://huggingface.co/llava-hf/llava-1.5-7b-hf
- **wav2vec2**: https://huggingface.co/facebook/wav2vec2-base
- **Ollama**: https://ollama.com
- **PEFT/LoRA**: https://github.com/huggingface/peft
- **FastAPI**: https://fastapi.tiangolo.com

---

## 📝 Quick Reference Card

| What | Command/URL |
|------|-------------|
| **Start Stack** | `./jam_mode.bat` or `./jam_mode.sh` |
| **Web UI** | http://localhost:8010 |
| **API Docs** | http://localhost:8010/docs |
| **Metrics** | http://localhost:8020/metrics |
| **Test APIs** | `curl http://localhost:8010/ping` |
| **Run Benchmarks** | `python llm_agent_testbench.py` |
| **Train Model** | `python audio_lora_train.py` |
| **Setup Ollama** | `.\ollama_stack_bootstrap.ps1` |
| **View Logs** | `cat logs/*.log` |
| **Examples** | `python examples/integration_demo.py` |

---

**Version**: 1.0.0  
**Last Updated**: January 29, 2026  
**Status**: Production Ready ✅

Need help? Check [README.md](README.md) or [docs/](../../docs/)
