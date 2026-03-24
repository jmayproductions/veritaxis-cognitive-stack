# MaySkull LLM Stack - README

> Local-first multimodal AI stack for MaySkull Core

## 🎯 Overview

The MaySkull LLM Stack is a collection of local-first AI services providing:

- 🖼️ **Image Captioning** (LLaVA)
- 🎵 **Audio Genre Classification** (LoRA-tuned wav2vec2)
- 📚 **Text RAG** (Ollama + LangChain + FAISS)
- 🎛️ **Multimodal Inference** (Image + Audio combined)
- 📊 **System Monitoring** (CPU, RAM, GPU, QPS)

## 📁 Structure

```
scripts/llm_stack/
├── model_registry.json         # Model configurations
├── agent_memory.json            # Inference run history
├── skull_orchestrator.py        # Core task router
├── audio_lora_train.py          # Audio classifier training
├── multimodal_mixbot.py         # MixBot API (port 8010)
├── monitor_api.py               # Metrics API (port 8020)
├── ollama_stack_bootstrap.ps1   # Ollama setup script
├── jam_mode.bat                 # Windows launcher
├── jam_mode.sh                  # Linux/Mac launcher
├── frontend/
│   └── mixbot_ui.html          # Web UI
└── logs/                        # Service logs (auto-created)
```

## 🚀 Quick Start

### 1. Prerequisites

**Windows:**
```powershell
# Install Python 3.10+
# Create virtual environment
cd S:\Stack Template\frameworks\MaySkull_Core
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn python-multipart
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install transformers peft torchaudio scikit-learn pillow

# Optional: GPU monitoring
pip install pynvml

# Optional: RAG features
pip install langchain langchain-community faiss-cpu sentence-transformers
```

**Linux/Mac:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Setup Ollama (Optional for RAG)

**Windows:**
```powershell
# Run as Administrator
cd scripts\llm_stack
.\ollama_stack_bootstrap.ps1
```

**Linux/Mac:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve &
ollama pull llama2
```

### 3. Launch Stack

**Windows:**
```powershell
cd scripts\llm_stack
.\jam_mode.bat
```

**Linux/Mac:**
```bash
cd scripts/llm_stack
chmod +x jam_mode.sh
./jam_mode.sh
```

This will:
- Start Ollama (if installed)
- Launch MixBot API on `http://localhost:8010`
- Launch Monitor API on `http://localhost:8020`
- Open web UI in browser

## 🎮 Usage

### Web UI

Open `http://localhost:8010` or the auto-opened `mixbot_ui.html`:
1. Upload an image (.jpg, .png)
2. Upload an audio file (.wav)
3. Click "Run Inference"
4. View caption + genre classification

### API Endpoints

**MixBot API** (`http://localhost:8010`)

```bash
# Multimodal inference
curl -X POST http://localhost:8010/mixbot \
  -F "image=@scene.jpg" \
  -F "audio=@song.wav"

# Image captioning only
curl -X POST http://localhost:8010/caption \
  -F "image=@scene.jpg"

# Audio classification only
curl -X POST http://localhost:8010/classify \
  -F "audio=@song.wav"

# Health check
curl http://localhost:8010/ping
```

**Monitor API** (`http://localhost:8020`)

```bash
# System metrics
curl http://localhost:8020/metrics

# Health check
curl http://localhost:8020/ping
```

### Python SDK

```python
from skull_orchestrator import SkullOrchestrator
from PIL import Image
import torchaudio

# Initialize orchestrator
router = SkullOrchestrator()

# Image captioning
image = Image.open("scene.jpg")
caption = router.route("image_caption", image)
print(f"Caption: {caption}")

# Audio classification
waveform, _ = torchaudio.load("song.wav")
genre = router.route("audio_classify", waveform.squeeze().numpy())
print(f"Genre: {genre}")

# List available models
router.list_models()
```

## 🧪 Training Audio Classifier

To train your own audio genre classifier:

1. Organize audio files:
```
MaySkull_Core/.data/audio_genres/
├── jazz/
│   ├── song1.wav
│   └── song2.wav
├── rock/
│   ├── song1.wav
│   └── song2.wav
└── ...
```

2. Run training:
```bash
cd scripts/llm_stack
python audio_lora_train.py
```

3. Model saved to: `.data/models/audio_genre_lora.pt`

## 📊 Monitoring

Access system metrics at `http://localhost:8020/metrics`:

```json
{
  "cpu_percent": 15.8,
  "ram_used_mb": 9381,
  "ram_total_mb": 16384,
  "gpu_vram_used_mb": 4120,
  "gpu_vram_total_mb": 12288,
  "qps": {
    "ping": 5,
    "metrics": 2
  }
}
```

## 🔧 Configuration

Edit `model_registry.json` to add/modify models:

```json
{
  "my_custom_model": {
    "type": "image_classification",
    "framework": "transformers",
    "model_path": "path/to/model",
    "device": "auto",
    "description": "My custom model"
  }
}
```

## 🔥 Firewall Configuration

**Windows Firewall** (automated by `jam_mode.bat`):
```powershell
New-NetFirewallRule -DisplayName "MaySkull MixBot" -Direction Inbound -LocalPort 8010 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "MaySkull Monitor" -Direction Inbound -LocalPort 8020 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "Ollama API" -Direction Inbound -LocalPort 11434 -Protocol TCP -Action Allow
```

**Avast/Third-Party Antivirus:**
- Add exception for: `S:\Stack Template\frameworks\MaySkull_Core\scripts\llm_stack`
- Allow ports: 8010, 8020, 11434

## 📝 Logs

Service logs are saved to `scripts/llm_stack/logs/`:
- `mixbot.log` - MixBot API logs
- `monitor.log` - Monitor API logs  
- `ollama.log` - Ollama server logs

## 🛑 Stopping Services

**Windows:**
- Close terminal windows opened by `jam_mode.bat`
- Or: `taskkill /F /FI "WINDOWTITLE eq MaySkull*"`

**Linux/Mac:**
```bash
# Kill Python services
pkill -f "multimodal_mixbot.py"
pkill -f "monitor_api.py"

# Stop Ollama
pkill -f "ollama serve"
```

## 📚 Documentation

- Full module docs: [docs/FINAL_ROADMAP_MODULES.md](../../docs/FINAL_ROADMAP_MODULES.md)
- API docs: `http://localhost:8010/docs` (auto-generated)

## 🤝 Contributing

Part of MaySkull Core v1.0.0 - see main [README](../../README.md)

## 📄 License

MIT License - see [LICENSE](../../LICENSE)
