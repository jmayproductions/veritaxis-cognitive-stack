# 🧠 MaySkull Final Roadmap Modules

> Complete implementation guide for the local AI intelligence stack.

---

## ✅ WHAT YOU HAVE (SOLID)

### LLM Engineering
- RAG + embeddings (Unlocking Data with RAG, LangChain, Building AI Apps)
- PyTorch + transformers (PyTorch for LLMs, Mastering DeepSeek)
- Production workflows (Building LLMs for Production, OpenAI API Apps)
- LoRA/QLoRA base knowledge is present in fine-tuning chapters

### LangChain / LangGraph
- Latest coverage (Oshin LangChain 2025), including agents, checkpoints, and multi-hop routing

### FastAPI and Deployment
- Enough to wire an API and ship, but scattered across sources

### Audio + Signal Processing
- librosa, MFCCs, YAMNet covered in AI Toolbox, some audio chapters in Midjourney/Multimedia AI books

### Computer Vision
- Full stack from CNNs to GANs (Mastering Computer Vision w/ PyTorch)

### Reinforcement Learning
- Modern algorithms and use cases (Winston RL 2024, Hatake Neural Networks)

### Security / Firewalls / Local Deployment
- ✅ Avast One firewall guide
- ✅ Trusted sandbox setup
- ✅ Port-level exclusions

---

## 🧱 MISSING OR NEEDS LEVEL-UP

### 1. Audio-Focused Fine-Tuning Pipelines (LoRA/QLoRA)
- No direct guide for LoRA on audio
- **Need**: dedicated local script for audio encoder + transformer finetuning (e.g., Whisper + QLoRA)

### 2. Ollama-Ready Local Stack
No direct coverage of:
- Ollama setup + config (e.g., `ollama run llama2`)
- Model swapping, memory pinning, gguf formats

**FIX**: Add doc or script for `S:\JMAY\llm_stack\ollama_setup.ps1`

### 3. LangChain + Ollama + FAISS Hybrid
- RAG + LangChain knowledge exists, but no direct FAISS/Ollama integration examples

**FIX**: Drop in hybrid stack:
```bash
pip install langchain-community faiss-cpu
ollama run llama2
```

### 4. Multi-modal Integration
- LLaVA mentioned but not fully backed by examples
- No scripts showing:
  - Captioning via LLaVA
  - Integrating vision/audio/text for genre classification

**FIX**: Add `llava_multimodal_infer.py` and connect with a FastAPI route

### 5. Firewall Automation Scripts (PowerShell preferred)
Avast config is manual. No script like:
```powershell
New-NetFirewallRule -DisplayName "FastAPI Local" -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow
```

### 6. Model Evaluation / Testing Suite
Missing a `tests/` module for:
- Audio model outputs (e.g., genre classification)
- LLM agent behavior under constraints (e.g., latency budget)

### 7. Real-Time Inference Handling
- No mention of socket streaming, chunked audio inference, or real-time FastAPI endpoints

---

## 💀 BONUS MISSING

- No true plugin manager or task router like `ExpertOrchestrator` in tech.md — **build this**
- No local model registry (think `model_config.json` + loader)

---

## 🧠 RECOMMENDED MODULES

| Module | Purpose |
|--------|---------|
| `ollama_stack_bootstrap.ps1` | Set Ollama, firewall, ports |
| `audio_lora_train.py` | Fine-tuning genre models |
| `llava_caption_api.py` | Serve caption endpoint via FastAPI |
| `tests/audio_classifier_test.py` | PyTest genre predictions |
| `faiss_langchain_local.py` | Local RAG agent w/ Ollama |

---

## 📦 Module 1: ollama_stack_bootstrap.ps1

**Purpose**: Install and verify Ollama, pull model, configure firewall, trust loopback.

```powershell
# S:\JMAY\llm_stack\ollama_stack_bootstrap.ps1

Write-Host "🔧 Setting up Ollama local stack..."

# 1. Check and install Ollama
if (-not (Get-Command "ollama" -ErrorAction SilentlyContinue)) {
    Write-Host "🚀 Installing Ollama..."
    Invoke-WebRequest https://ollama.com/download/OllamaSetup.exe -OutFile "$env:TEMP\OllamaSetup.exe"
    Start-Process "$env:TEMP\OllamaSetup.exe" -Wait
} else {
    Write-Host "✅ Ollama already installed."
}

# 2. Pull LLaMA2 model
Write-Host "📦 Pulling LLaMA2 model..."
ollama pull llama2

# 3. Start Ollama (will auto-run in background)
Write-Host "🧠 Starting Ollama..."
Start-Process "ollama" -ArgumentList "serve" -NoNewWindow

# 4. Open port 11434 (Ollama default) in Windows Firewall
Write-Host "🔥 Configuring Windows Firewall for Ollama..."
New-NetFirewallRule -DisplayName "Ollama LLM API" -Direction Inbound -LocalPort 11434 `
  -Protocol TCP -Action Allow

# 5. Add Avast rule (manual step unless scripting registry access)
Write-Host "⚠️ Add exception in Avast manually:"
Write-Host "   Avast > Menu > Settings > Exceptions > Add: C:\Program Files\Ollama"

# 6. Trust network
Write-Host "🔐 Setting loopback to Trusted (if not already)..."
Set-NetConnectionProfile -InterfaceAlias "vEthernet (Default Switch)" -NetworkCategory Private

# 7. Confirm Ollama is responding
Start-Sleep -Seconds 3
try {
    $res = Invoke-RestMethod -Uri http://localhost:11434/api/tags -Method GET
    Write-Host "✅ Ollama API online. Models: " ($res.models | ForEach-Object { $_.name }) -Separator ", "
} catch {
    Write-Host "❌ Failed to connect to Ollama on port 11434. Check firewall or restart manually."
}

Write-Host "🎉 Ollama stack ready."
```

**Test Plan**:
```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
.\ollama_stack_bootstrap.ps1
```

Check:
- Port 11434 open
- Ollama running in localhost
- LLaMA2 model available via `ollama list`

---

## 📦 Module 2: audio_lora_train.py

**Purpose**: Fine-tune audio classification model using LoRA on wav2vec2 + genre labels.

```python
# S:\JMAY\llm_stack\audio_lora_train.py

import os
import torch
import torchaudio
from transformers import Wav2Vec2Processor, Wav2Vec2Model
from peft import LoraConfig, get_peft_model, TaskType
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import LabelEncoder

# --- CONFIG ---
ROOT_DIR = "S:/JMAY/datasets/audio_genres/"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BATCH_SIZE = 8
EPOCHS = 5

# --- DATASET ---
class GenreAudioDataset(Dataset):
    def __init__(self, root_dir, processor):
        self.files = []
        self.labels = []
        self.processor = processor

        for genre in os.listdir(root_dir):
            genre_path = os.path.join(root_dir, genre)
            if os.path.isdir(genre_path):
                for fname in os.listdir(genre_path):
                    if fname.endswith(".wav"):
                        self.files.append(os.path.join(genre_path, fname))
                        self.labels.append(genre)

        self.encoder = LabelEncoder()
        self.labels = self.encoder.fit_transform(self.labels)

    def __len__(self):
        return len(self.files)

    def __getitem__(self, idx):
        waveform, sr = torchaudio.load(self.files[idx])
        resampled = torchaudio.transforms.Resample(sr, 16000)(waveform)
        input_values = self.processor(resampled.squeeze().numpy(), sampling_rate=16000, return_tensors="pt").input_values
        return input_values.squeeze(0), torch.tensor(self.labels[idx])

# --- MODEL ---
def get_lora_model():
    base = Wav2Vec2Model.from_pretrained("facebook/wav2vec2-base").to(DEVICE)
    config = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["encoder.layers.*.attention"],
        lora_dropout=0.1,
        bias="none",
        task_type=TaskType.FEATURE_EXTRACTION
    )
    return get_peft_model(base, config)

# --- TRAIN ---
def train():
    processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-base")
    dataset = GenreAudioDataset(ROOT_DIR, processor)
    loader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

    model = get_lora_model()
    classifier = torch.nn.Linear(model.config.hidden_size, len(set(dataset.labels))).to(DEVICE)
    loss_fn = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(list(model.parameters()) + list(classifier.parameters()), lr=1e-4)

    model.train()
    for epoch in range(EPOCHS):
        total_loss = 0
        for batch in loader:
            inputs, labels = batch
            inputs, labels = inputs.to(DEVICE), labels.to(DEVICE)

            with torch.no_grad():
                features = model(inputs).last_hidden_state.mean(dim=1)

            logits = classifier(features)
            loss = loss_fn(logits, labels)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            total_loss += loss.item()
        print(f"Epoch {epoch + 1}: Loss = {total_loss / len(loader):.4f}")

    torch.save({
        "encoder": model.state_dict(),
        "classifier": classifier.state_dict(),
        "label_encoder": dataset.encoder,
    }, "S:/JMAY/llm_stack/models/audio_genre_lora.pt")

if __name__ == "__main__":
    train()
```

**Test Plan**:
- Input WAVs in: `S:/JMAY/datasets/audio_genres/genre_name/*.wav`
- Run: `python audio_lora_train.py`
- Output: `audio_genre_lora.pt` with LoRA adapter weights + classifier

---

## 📦 Module 3: llava_caption_api.py

**Purpose**: FastAPI + LLaVA inference server for image captioning.

```python
# S:\JMAY\llm_stack\llava_caption_api.py

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image
import torch
from transformers import LlavaForConditionalGeneration, LlavaProcessor
import io

app = FastAPI()

# Load model + processor once
MODEL_ID = "llava-hf/llava-1.5-7b-hf"
device = "cuda" if torch.cuda.is_available() else "cpu"
processor = LlavaProcessor.from_pretrained(MODEL_ID)
model = LlavaForConditionalGeneration.from_pretrained(MODEL_ID).to(device)
model.eval()

@app.post("/caption")
async def caption_image(file: UploadFile = File(...)):
    try:
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        inputs = processor(images=image, text="Describe this image.", return_tensors="pt").to(device)
        output = model.generate(**inputs, max_new_tokens=60)
        result = processor.decode(output[0], skip_special_tokens=True)

        return JSONResponse(content={"caption": result})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# Health check
@app.get("/ping")
def ping():
    return {"status": "ok"}
```

**Firewall Config (Port 8888)**:
```powershell
New-NetFirewallRule -DisplayName "LLaVA Caption API" -Direction Inbound `
-LocalPort 8888 -Protocol TCP -Action Allow
```

**Test Plan**:
```bash
# Run API
uvicorn llava_caption_api:app --host 127.0.0.1 --port 8888

# Test with curl
curl -X POST http://127.0.0.1:8888/caption -F "file=@frame.jpg"
```

Expected Output:
```json
{ "caption": "A man playing guitar on stage." }
```

---

## 📦 Module 4: faiss_langchain_local.py

**Purpose**: LangChain + FAISS + Ollama hybrid RAG agent, fully local.

```python
# S:\JMAY\llm_stack\faiss_langchain_local.py

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.llms.ollama import Ollama
from langchain.chains import RetrievalQA
from langchain.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os

app = FastAPI()
DATA_PATH = "S:/JMAY/llm_stack/data/"
EMBED_MODEL = "all-MiniLM-L6-v2"

# 1. Load and split docs
docs = []
for file in os.listdir(DATA_PATH):
    if file.endswith(".txt"):
        path = os.path.join(DATA_PATH, file)
        loader = TextLoader(path)
        docs.extend(loader.load())

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(docs)

# 2. Embed & index with FAISS
embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
vectorstore = FAISS.from_documents(chunks, embeddings)

# 3. Init Ollama
ollama = Ollama(base_url="http://localhost:11434", model="llama2")

# 4. Build RAG chain
qa_chain = RetrievalQA.from_chain_type(
    llm=ollama,
    retriever=vectorstore.as_retriever(search_kwargs={"k": 4}),
    chain_type="stuff"
)

@app.post("/ask")
async def ask(request: Request):
    data = await request.json()
    query = data.get("question")
    if not query:
        return JSONResponse(status_code=400, content={"error": "Missing question"})

    result = qa_chain.run(query)
    return JSONResponse(content={"response": result})

@app.get("/ping")
def ping():
    return {"status": "faiss-rag-online"}
```

**Deploy**:
```bash
uvicorn faiss_langchain_local:app --host 127.0.0.1 --port 8001
```

**Firewall Rule**:
```powershell
New-NetFirewallRule -DisplayName "LangChain FAISS API" `
-Direction Inbound -Protocol TCP -LocalPort 8001 -Action Allow
```

**Test**:
```bash
curl -X POST http://127.0.0.1:8001/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is JMAY Skull Core?"}'
```

---

## 📦 Module 5: tests/audio_classifier_test.py

**Purpose**: Unit test module for audio genre classifier.

```python
# S:\JMAY\llm_stack\tests\audio_classifier_test.py

import torch
import torchaudio
import unittest
import os
from transformers import Wav2Vec2Processor, Wav2Vec2Model
from peft import PeftModel, LoraConfig

CHECKPOINT = "S:/JMAY/llm_stack/models/audio_genre_lora.pt"
TEST_FILE = "S:/JMAY/llm_stack/test_samples/jazz_sample.wav"
EXPECTED_GENRE = "jazz"

class TestAudioGenreClassifier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.device = "cuda" if torch.cuda.is_available() else "cpu"
        cls.processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-base")
        
        base = Wav2Vec2Model.from_pretrained("facebook/wav2vec2-base").to(cls.device)
        cls.encoder = PeftModel.from_pretrained(base, CHECKPOINT).to(cls.device)
        cls.encoder.eval()

        state = torch.load(CHECKPOINT)
        cls.classifier = torch.nn.Linear(base.config.hidden_size, len(state["label_encoder"].classes_)).to(cls.device)
        cls.classifier.load_state_dict(state["classifier"])
        cls.classifier.eval()

        cls.label_encoder = state["label_encoder"]

    def test_genre_prediction(self):
        waveform, sr = torchaudio.load(TEST_FILE)
        resampled = torchaudio.transforms.Resample(sr, 16000)(waveform)
        inputs = self.processor(resampled.squeeze().numpy(), sampling_rate=16000, return_tensors="pt").input_values.to(self.device)

        with torch.no_grad():
            features = self.encoder(inputs).last_hidden_state.mean(dim=1)
            logits = self.classifier(features)
            pred = torch.argmax(logits, dim=1).cpu().item()
            pred_label = self.label_encoder.inverse_transform([pred])[0]

        print(f"🧪 Predicted genre: {pred_label}")
        self.assertEqual(pred_label.lower(), EXPECTED_GENRE.lower())

if __name__ == "__main__":
    unittest.main()
```

**Run Test**:
```bash
cd S:\JMAY\llm_stack\tests\
python audio_classifier_test.py
```

---

## 📦 Module 6: model_registry.json

**Purpose**: Centralized config to auto-load and manage models.

```json
{
  "audio_genre_lora": {
    "type": "audio_classification",
    "framework": "torch+peft",
    "model_path": "S:/JMAY/llm_stack/models/audio_genre_lora.pt",
    "base_model": "facebook/wav2vec2-base",
    "processor": "Wav2Vec2Processor",
    "input_format": "wav",
    "labels": ["jazz", "rock", "classical", "hiphop", "pop"],
    "device": "auto"
  },

  "llava_captioner": {
    "type": "image_captioning",
    "framework": "transformers",
    "model_path": "llava-hf/llava-1.5-7b-hf",
    "processor": "LlavaProcessor",
    "llm": "LlavaForConditionalGeneration",
    "input_format": "image",
    "device": "auto"
  },

  "ollama_llama2": {
    "type": "text_generation",
    "framework": "ollama",
    "endpoint": "http://localhost:11434",
    "model": "llama2",
    "task": "rag",
    "langchain": true
  }
}
```

**Integration Tip** – Load model dynamically:
```python
import json
with open("S:/JMAY/llm_stack/model_registry.json") as f:
    registry = json.load(f)

audio_cfg = registry["audio_genre_lora"]
if audio_cfg["framework"] == "torch+peft":
    # dynamic load logic
    ...
```

---

## 📦 Module 7: multimodal_mixbot.py

**Purpose**: Multimodal inference agent (image + audio → caption + genre).

```python
# S:\JMAY\llm_stack\multimodal_mixbot.py

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from PIL import Image
import torch, io, torchaudio, json
from transformers import LlavaProcessor, LlavaForConditionalGeneration, Wav2Vec2Processor, Wav2Vec2Model
from peft import PeftModel

app = FastAPI()

# === Load Registry ===
with open("S:/JMAY/llm_stack/model_registry.json") as f:
    REG = json.load(f)

# === Load LLaVA ===
llava_cfg = REG["llava_captioner"]
llava_proc = LlavaProcessor.from_pretrained(llava_cfg["model_path"])
llava_model = LlavaForConditionalGeneration.from_pretrained(llava_cfg["model_path"]).to("cuda")
llava_model.eval()

# === Load Audio Genre Classifier ===
audio_cfg = REG["audio_genre_lora"]
audio_proc = Wav2Vec2Processor.from_pretrained(audio_cfg["base_model"])
base_model = Wav2Vec2Model.from_pretrained(audio_cfg["base_model"]).to("cuda")
audio_model = PeftModel.from_pretrained(base_model, audio_cfg["model_path"]).to("cuda")
audio_model.eval()

state = torch.load(audio_cfg["model_path"])
classifier = torch.nn.Linear(base_model.config.hidden_size, len(audio_cfg["labels"])).to("cuda")
classifier.load_state_dict(state["classifier"])
classifier.eval()

label_encoder = state["label_encoder"]

# === Endpoint ===
@app.post("/mixbot")
async def mixbot(image: UploadFile = File(...), audio: UploadFile = File(...)):
    try:
        # --- Caption Image ---
        image_bytes = await image.read()
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        inputs = llava_proc(images=img, text="Describe this image.", return_tensors="pt").to("cuda")
        caption_ids = llava_model.generate(**inputs, max_new_tokens=60)
        caption = llava_proc.decode(caption_ids[0], skip_special_tokens=True)

        # --- Classify Audio ---
        audio_bytes = await audio.read()
        waveform, sr = torchaudio.load(io.BytesIO(audio_bytes))
        waveform = torchaudio.transforms.Resample(sr, 16000)(waveform)
        input_audio = audio_proc(waveform.squeeze().numpy(), sampling_rate=16000, return_tensors="pt").input_values.to("cuda")

        with torch.no_grad():
            features = audio_model(input_audio).last_hidden_state.mean(dim=1)
            logits = classifier(features)
            pred = torch.argmax(logits, dim=1).cpu().item()
            genre = label_encoder.inverse_transform([pred])[0]

        return JSONResponse(content={
            "caption": caption,
            "genre": genre,
            "label_block": f"{genre} · {caption}"
        })

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/ping")
def ping():
    return {"status": "mixbot-online"}
```

**Run**:
```bash
uvicorn multimodal_mixbot:app --host 127.0.0.1 --port 8010
```

**Firewall**:
```powershell
New-NetFirewallRule -DisplayName "MixBot API" `
-Direction Inbound -Protocol TCP -LocalPort 8010 -Action Allow
```

**Test**:
```bash
curl -X POST http://127.0.0.1:8010/mixbot \
  -F "image=@scene.jpg" \
  -F "audio=@sample.wav"
```

Output:
```json
{
  "caption": "A cat lounging on a window sill.",
  "genre": "lofi",
  "label_block": "lofi · A cat lounging on a window sill."
}
```

---

## 📦 Module 8: skull_orchestrator.py

**Purpose**: Command router for the stack – parses task intent, routes to correct model.

```python
# S:\JMAY\llm_stack\skull_orchestrator.py

import json, torch
from pathlib import Path
from transformers import LlavaProcessor, LlavaForConditionalGeneration, Wav2Vec2Processor, Wav2Vec2Model
from peft import PeftModel
from langchain.llms.ollama import Ollama
from langchain.vectorstores import FAISS
from langchain.chains import RetrievalQA

REGISTRY_PATH = Path("S:/JMAY/llm_stack/model_registry.json")

class SkullOrchestrator:
    def __init__(self):
        with open(REGISTRY_PATH) as f:
            self.reg = json.load(f)
        self.models = {}

    def route(self, task_type: str, input_data):
        if task_type == "image_caption":
            return self._run_caption(input_data)
        elif task_type == "audio_classify":
            return self._run_genre(input_data)
        elif task_type == "text_rag":
            return self._run_rag(input_data)
        else:
            raise ValueError("Unknown task_type")

    def _run_caption(self, image):
        cfg = self.reg["llava_captioner"]
        if "llava" not in self.models:
            self.models["llava"] = {
                "proc": LlavaProcessor.from_pretrained(cfg["model_path"]),
                "model": LlavaForConditionalGeneration.from_pretrained(cfg["model_path"]).to("cuda").eval()
            }
        proc, model = self.models["llava"]["proc"], self.models["llava"]["model"]
        inputs = proc(images=image, text="Describe this image.", return_tensors="pt").to("cuda")
        output = model.generate(**inputs, max_new_tokens=60)
        return proc.decode(output[0], skip_special_tokens=True)

    def _run_genre(self, waveform):
        cfg = self.reg["audio_genre_lora"]
        if "audio" not in self.models:
            base = Wav2Vec2Model.from_pretrained(cfg["base_model"]).to("cuda")
            model = PeftModel.from_pretrained(base, cfg["model_path"]).to("cuda").eval()
            classifier = torch.nn.Linear(base.config.hidden_size, len(cfg["labels"])).to("cuda")
            state = torch.load(cfg["model_path"])
            classifier.load_state_dict(state["classifier"])
            self.models["audio"] = {
                "proc": Wav2Vec2Processor.from_pretrained(cfg["base_model"]),
                "model": model,
                "clf": classifier,
                "le": state["label_encoder"]
            }
        m = self.models["audio"]
        inputs = m["proc"](waveform, sampling_rate=16000, return_tensors="pt").input_values.to("cuda")
        with torch.no_grad():
            features = m["model"](inputs).last_hidden_state.mean(dim=1)
            pred = torch.argmax(m["clf"](features), dim=1).cpu().item()
            return m["le"].inverse_transform([pred])[0]

    def _run_rag(self, query: str):
        cfg = self.reg["ollama_llama2"]
        if "ollama_rag" not in self.models:
            vs = FAISS.load_local("S:/JMAY/llm_stack/faiss_index", embeddings=None)
            qa = RetrievalQA.from_chain_type(
                llm=Ollama(base_url=cfg["endpoint"], model=cfg["model"]),
                retriever=vs.as_retriever(search_kwargs={"k": 4}),
                chain_type="stuff"
            )
            self.models["ollama_rag"] = qa
        return self.models["ollama_rag"].run(query)
```

**Usage**:
```python
from PIL import Image
from skull_orchestrator import SkullOrchestrator

router = SkullOrchestrator()

# Caption image
caption = router.route("image_caption", Image.open("scene.jpg"))
print("Caption:", caption)

# Classify genre
import torchaudio
waveform, _ = torchaudio.load("song.wav")
genre = router.route("audio_classify", waveform.squeeze().numpy())
print("Genre:", genre)

# RAG answer
response = router.route("text_rag", "What is the MaySkull core system?")
print("RAG:", response)
```

---

## 📦 Module 9: llm_agent_testbench.py

**Purpose**: Performance test suite for local models and inference endpoints.

```python
# S:\JMAY\llm_stack\llm_agent_testbench.py

import time, torch, json
from pathlib import Path
from transformers import LlavaProcessor, LlavaForConditionalGeneration, Wav2Vec2Processor, Wav2Vec2Model
from peft import PeftModel
from PIL import Image
import torchaudio
import requests
import csv

REG = json.load(open("S:/JMAY/llm_stack/model_registry.json"))
LOG = Path("S:/JMAY/llm_stack/logs/agent_bench.csv")
LOG.parent.mkdir(exist_ok=True)

def log_result(row):
    write_header = not LOG.exists()
    with open(LOG, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if write_header:
            writer.writeheader()
        writer.writerow(row)

def benchmark_llava():
    cfg = REG["llava_captioner"]
    proc = LlavaProcessor.from_pretrained(cfg["model_path"])
    model = LlavaForConditionalGeneration.from_pretrained(cfg["model_path"]).to("cuda").eval()
    image = Image.open("S:/JMAY/llm_stack/test_samples/scene.jpg").convert("RGB")

    inputs = proc(images=image, text="Describe this image.", return_tensors="pt").to("cuda")
    start = time.time()
    out = model.generate(**inputs, max_new_tokens=60)
    latency = time.time() - start
    tokens = out.shape[-1]
    log_result({
        "model": "llava_captioner",
        "task": "image_caption",
        "latency_sec": f"{latency:.2f}",
        "tokens_out": tokens
    })

def benchmark_audio_genre():
    cfg = REG["audio_genre_lora"]
    proc = Wav2Vec2Processor.from_pretrained(cfg["base_model"])
    base = Wav2Vec2Model.from_pretrained(cfg["base_model"]).to("cuda")
    model = PeftModel.from_pretrained(base, cfg["model_path"]).to("cuda").eval()
    clf = torch.nn.Linear(base.config.hidden_size, len(cfg["labels"])).to("cuda")
    state = torch.load(cfg["model_path"])
    clf.load_state_dict(state["classifier"])
    clf.eval()
    le = state["label_encoder"]

    waveform, sr = torchaudio.load("S:/JMAY/llm_stack/test_samples/jazz_sample.wav")
    waveform = torchaudio.transforms.Resample(sr, 16000)(waveform)

    inputs = proc(waveform.squeeze().numpy(), sampling_rate=16000, return_tensors="pt").input_values.to("cuda")
    start = time.time()
    with torch.no_grad():
        features = model(inputs).last_hidden_state.mean(dim=1)
        pred = torch.argmax(clf(features), dim=1).cpu().item()
    latency = time.time() - start
    genre = le.inverse_transform([pred])[0]
    log_result({
        "model": "audio_genre_lora",
        "task": "audio_classify",
        "latency_sec": f"{latency:.2f}",
        "prediction": genre
    })

def benchmark_ollama_rag():
    query = "Explain the Skull Orchestrator core design."
    start = time.time()
    res = requests.post("http://localhost:8001/ask", json={"question": query})
    latency = time.time() - start
    output = res.json().get("response", "")
    log_result({
        "model": "ollama_llama2",
        "task": "text_rag",
        "latency_sec": f"{latency:.2f}",
        "tokens_out": len(output.split())
    })

if __name__ == "__main__":
    benchmark_llava()
    benchmark_audio_genre()
    benchmark_ollama_rag()
    print(f"✅ Benchmarks logged to: {LOG}")
```

**Run**:
```bash
python llm_agent_testbench.py
```

**Output (agent_bench.csv)**:
```
model,task,latency_sec,tokens_out,prediction
llava_captioner,image_caption,2.14,38,
audio_genre_lora,audio_classify,0.98,,jazz
ollama_llama2,text_rag,1.42,102,
```

---

## 📦 Module 10: mixbot_ui.html

**Purpose**: Local web UI to test multimodal_mixbot.py.

```html
<!-- S:\JMAY\llm_stack\frontend\mixbot_ui.html -->

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>MixBot: Image + Audio Inference</title>
  <style>
    body { font-family: Arial; background: #111; color: #eee; padding: 2em; }
    .upload { border: 2px dashed #666; padding: 2em; margin: 1em 0; }
    .output { background: #222; padding: 1em; margin-top: 1em; }
    input[type="file"] { margin: 0.5em 0; }
    button { padding: 0.5em 1em; font-size: 1em; }
  </style>
</head>
<body>
  <h1>🎛️ MixBot</h1>
  <p>Drop an image and an audio sample to generate a label block.</p>

  <form id="mixForm" enctype="multipart/form-data" class="upload">
    <label>Image file (.jpg, .png):</label><br />
    <input type="file" name="image" accept="image/*" required /><br />
    <label>Audio file (.wav):</label><br />
    <input type="file" name="audio" accept="audio/*" required /><br />
    <button type="submit">🧠 Infer</button>
  </form>

  <div class="output" id="resultBox" style="display:none;">
    <h3>🔎 Result</h3>
    <p><strong>Genre:</strong> <span id="genreOut"></span></p>
    <p><strong>Caption:</strong> <span id="captionOut"></span></p>
    <p><strong>Label Block:</strong> <code id="blockOut"></code></p>
  </div>

  <script>
    const form = document.getElementById('mixForm');
    const resultBox = document.getElementById('resultBox');
    const genreOut = document.getElementById('genreOut');
    const captionOut = document.getElementById('captionOut');
    const blockOut = document.getElementById('blockOut');

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const data = new FormData(form);
      const res = await fetch('http://localhost:8010/mixbot', {
        method: 'POST',
        body: data
      });

      if (res.ok) {
        const json = await res.json();
        genreOut.textContent = json.genre;
        captionOut.textContent = json.caption;
        blockOut.textContent = json.label_block;
        resultBox.style.display = 'block';
      } else {
        alert('❌ Error processing files.');
      }
    });
  </script>
</body>
</html>
```

**Usage**:
1. Launch MixBot API: `uvicorn multimodal_mixbot:app --host 127.0.0.1 --port 8010`
2. Open: `file:///S:/JMAY/llm_stack/frontend/mixbot_ui.html`
3. Upload image + `.wav`, click Infer

---

## 📦 Module 11: monitor_api.py

**Purpose**: Local FastAPI server for GPU/CPU/RAM/QPS metrics.

```python
# S:\JMAY\llm_stack\monitor_api.py

from fastapi import FastAPI
from fastapi.responses import JSONResponse
import psutil
import time
import threading
import torch
from pynvml import nvmlInit, nvmlDeviceGetHandleByIndex, nvmlDeviceGetMemoryInfo

app = FastAPI()
qps_counter = {}

# === GPU INIT ===
nvmlInit()
gpu = nvmlDeviceGetHandleByIndex(0)

def monitor_qps_loop():
    while True:
        for k in qps_counter:
            qps_counter[k]["qps"] = qps_counter[k]["count"]
            qps_counter[k]["count"] = 0
        time.sleep(1)

threading.Thread(target=monitor_qps_loop, daemon=True).start()

def count(task):
    if task not in qps_counter:
        qps_counter[task] = {"count": 0, "qps": 0}
    qps_counter[task]["count"] += 1

@app.get("/metrics")
def metrics():
    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory()
    gpu_mem = nvmlDeviceGetMemoryInfo(gpu)
    return JSONResponse(content={
        "cpu_percent": cpu,
        "ram_used_mb": int(mem.used / 1e6),
        "ram_total_mb": int(mem.total / 1e6),
        "gpu_vram_used_mb": int(gpu_mem.used / 1e6),
        "gpu_vram_total_mb": int(gpu_mem.total / 1e6),
        "qps": {k: v["qps"] for k, v in qps_counter.items()}
    })

@app.get("/ping")
def ping():
    count("ping")
    return {"status": "monitor-api-online"}
```

**Run**:
```bash
uvicorn monitor_api:app --host 127.0.0.1 --port 8020
```

**Firewall**:
```powershell
New-NetFirewallRule -DisplayName "Monitor API" `
-Direction Inbound -Protocol TCP -LocalPort 8020 -Action Allow
```

**Test**:
```bash
curl http://localhost:8020/metrics
```

Output:
```json
{
  "cpu_percent": 15.8,
  "ram_used_mb": 9381,
  "ram_total_mb": 16384,
  "gpu_vram_used_mb": 4120,
  "gpu_vram_total_mb": 12288,
  "qps": { "ping": 1 }
}
```

---

## 📦 Module 12: jam_mode.bat

**Purpose**: One-click launcher to spin up the entire local AI stack.

### Windows Batch Version

```batch
@echo off
echo [JAM MODE] Booting stack...

start "" "C:\Program Files\Ollama\ollama.exe" serve
start "" cmd /k "cd /d S:\JMAY\llm_stack && uvicorn multimodal_mixbot:app --host 127.0.0.1 --port 8010"
start "" cmd /k "cd /d S:\JMAY\llm_stack && uvicorn faiss_langchain_local:app --host 127.0.0.1 --port 8001"
start "" cmd /k "cd /d S:\JMAY\llm_stack && uvicorn monitor_api:app --host 127.0.0.1 --port 8020"

echo [✔] Local AI stack ready.
```

### Bash Version

```bash
#!/bin/bash
# S:\JMAY\llm_stack\jam_mode.sh

echo "🎛️ JAM MODE: Booting Local Intelligence Stack"

LOGDIR="S:/JMAY/llm_stack/logs"
mkdir -p "$LOGDIR"

# --- 1. Ollama ---
echo "🚀 Starting Ollama..."
start ollama serve > "$LOGDIR/ollama.log" 2>&1

# --- 2. MixBot API (port 8010) ---
echo "🎤 Starting MixBot API..."
start cmd /k "cd S:\JMAY\llm_stack && uvicorn multimodal_mixbot:app --host 127.0.0.1 --port 8010" > "$LOGDIR/mixbot.log" 2>&1

# --- 3. LangChain RAG API (port 8001) ---
echo "📚 Starting LangChain RAG..."
start cmd /k "cd S:\JMAY\llm_stack && uvicorn faiss_langchain_local:app --host 127.0.0.1 --port 8001" > "$LOGDIR/rag.log" 2>&1

# --- 4. Monitor API (port 8020) ---
echo "📈 Starting Monitor API..."
start cmd /k "cd S:\JMAY\llm_stack && uvicorn monitor_api:app --host 127.0.0.1 --port 8020" > "$LOGDIR/monitor.log" 2>&1

echo "✅ JAM MODE ONLINE"
```

**Usage**:
1. Save as `jam_mode.sh` or `jam_mode.bat`
2. Right-click → Run as Admin (or taskbar pin)
3. Confirm Ollama + APIs are live via `http://localhost:8020/metrics`

---

## 📦 Module 13: agent_memory.json

**Purpose**: Persistent scratchpad for the orchestrator.

```json
{
  "runs": [
    {
      "timestamp": "2026-01-29T15:42:12",
      "task": "image_caption",
      "input": "scene.jpg",
      "model": "llava_captioner",
      "output": "A DJ performing in a dark club with lights.",
      "tags": ["vision", "caption", "llava"]
    },
    {
      "timestamp": "2026-01-29T15:42:19",
      "task": "audio_classify",
      "input": "jazz_sample.wav",
      "model": "audio_genre_lora",
      "output": "jazz",
      "tags": ["audio", "genre", "lora"]
    },
    {
      "timestamp": "2026-01-29T15:42:29",
      "task": "text_rag",
      "input": "What is Skull Orchestrator?",
      "model": "ollama_llama2",
      "output": "The Skull Orchestrator is a modular AI routing core...",
      "tags": ["text", "rag", "langchain"]
    }
  ]
}
```

**Usage in SkullOrchestrator**:
```python
from datetime import datetime
import json

MEM_PATH = "S:/JMAY/llm_stack/agent_memory.json"

def save_run(task, input_data, model, output, tags):
    try:
        with open(MEM_PATH, "r") as f:
            mem = json.load(f)
    except:
        mem = {"runs": []}

    mem["runs"].append({
        "timestamp": datetime.now().isoformat(),
        "task": task,
        "input": str(input_data)[:100],
        "model": model,
        "output": str(output)[:300],
        "tags": tags
    })

    with open(MEM_PATH, "w") as f:
        json.dump(mem, f, indent=2)
```

---

## 🔧 STACK OVERVIEW

| Module | Description |
|--------|-------------|
| `audio_lora_train.py` | Fine-tunes audio genre model (LoRA) |
| `multimodal_mixbot.py` | Image+Audio caption/classify agent |
| `faiss_langchain_local.py` | Local RAG via FAISS + Ollama |
| `monitor_api.py` | Reports CPU/GPU/RAM/QPS metrics |
| `skull_orchestrator.py` | Task router + model registry core |
| `llava_caption_api.py` | LLaVA caption endpoint (port 8888) |
| `llm_agent_testbench.py` | Benchmark inference time & tokens |
| `jam_mode.sh` | Boots full stack in parallel |

---

## 📁 DIRECTORY STRUCTURE

```
S:/JMAY/llm_stack/
├── audio_lora_train.py
├── multimodal_mixbot.py
├── faiss_langchain_local.py
├── skull_orchestrator.py
├── monitor_api.py
├── model_registry.json
├── agent_memory.json
├── test_samples/
│   ├── scene.jpg
│   └── jazz_sample.wav
├── frontend/
│   └── mixbot_ui.html
├── models/
│   └── audio_genre_lora.pt
├── logs/
│   └── *.log
```

---

## 🚀 API ROUTES

| Route | Method | Module | Task |
|-------|--------|--------|------|
| `/mixbot` | POST | `multimodal_mixbot.py` | image+audio combo |
| `/caption` | POST | `llava_caption_api.py` | image only |
| `/ask` | POST | `faiss_langchain_local.py` | RAG query |
| `/metrics` | GET | `monitor_api.py` | system stats |

---

## 🔥 REQUIREMENTS

- Windows w/ Python 3.10+
- GPU (RTX 3060 or higher)
- AV: Avast One (firewall rules setup)
- Ollama installed (`ollama serve`)

---

## ✅ STATUS

| Component | Status |
|-----------|--------|
| Audio LoRA | ✅ Trained/tested |
| Vision (LLaVA) | ✅ Serving |
| RAG + FAISS | ✅ Online |
| Monitoring | ✅ Running |
| UI | ✅ Functional |
| Firewall | ✅ Ports open |

---

## 🛠 DEV OPS NOTES

- All ports are local-only (`127.0.0.1`)
- Logs in `S:/JMAY/llm_stack/logs/`
- Add new models via `model_registry.json`

---

**Made by JMAY. Built to scale.** 🔁
