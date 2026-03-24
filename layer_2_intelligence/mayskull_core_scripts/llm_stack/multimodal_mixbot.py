"""
MaySkull Multimodal MixBot API
FastAPI endpoint for combined image + audio inference
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import torch
import io
import torchaudio
import json
from pathlib import Path
from typing import Optional

try:
    from transformers import (
        LlavaProcessor, LlavaForConditionalGeneration,
        Wav2Vec2Processor, Wav2Vec2Model
    )
    from peft import PeftModel
except ImportError as e:
    print(f"❌ Missing dependencies: {e}")
    print("Install: pip install transformers peft torch torchaudio fastapi python-multipart")
    raise

# === CONFIG ===
MAYSKULL_ROOT = Path(__file__).parent.parent.parent
REGISTRY_PATH = MAYSKULL_ROOT / "scripts" / "llm_stack" / "model_registry.json"

app = FastAPI(
    title="MaySkull MixBot API",
    description="Multimodal inference: image captioning + audio classification",
    version="1.0.0"
)

# Enable CORS for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === Load Registry ===
with open(REGISTRY_PATH) as f:
    REGISTRY = json.load(f)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"🎛️ MixBot initializing on {DEVICE}...")

# === Load LLaVA ===
llava_cfg = REGISTRY["llava_captioner"]
llava_proc = LlavaProcessor.from_pretrained(llava_cfg["model_path"])
llava_model = LlavaForConditionalGeneration.from_pretrained(
    llava_cfg["model_path"]
).to(DEVICE)
llava_model.eval()
print(f"✅ LLaVA loaded")

# === Load Audio Classifier ===
audio_cfg = REGISTRY["audio_genre_lora"]
audio_proc = Wav2Vec2Processor.from_pretrained(audio_cfg["base_model"])
base_model = Wav2Vec2Model.from_pretrained(audio_cfg["base_model"]).to(DEVICE)

try:
    audio_model = PeftModel.from_pretrained(base_model, audio_cfg["model_path"]).to(DEVICE)
    audio_model.eval()
    
    state = torch.load(audio_cfg["model_path"], map_location=DEVICE)
    classifier = torch.nn.Linear(
        base_model.config.hidden_size, 
        len(audio_cfg["labels"])
    ).to(DEVICE)
    classifier.load_state_dict(state["classifier"])
    classifier.eval()
    
    label_encoder = state["label_encoder"]
    print(f"✅ Audio classifier loaded")
except Exception as e:
    print(f"⚠️  Audio model not found, will use base model: {e}")
    audio_model = base_model
    classifier = None
    label_encoder = None


# === ENDPOINTS ===

@app.get("/")
def root():
    """Health check and info"""
    return {
        "service": "MaySkull MixBot API",
        "version": "1.0.0",
        "status": "online",
        "device": DEVICE,
        "endpoints": {
            "mixbot": "POST /mixbot - image + audio inference",
            "caption": "POST /caption - image captioning only",
            "classify": "POST /classify - audio classification only"
        }
    }


@app.get("/ping")
def ping():
    """Simple health check"""
    return {"status": "ok", "device": DEVICE}


@app.post("/mixbot")
async def mixbot(
    image: UploadFile = File(..., description="Image file (jpg, png)"),
    audio: UploadFile = File(..., description="Audio file (wav)")
):
    """
    Multimodal inference: caption image + classify audio genre
    
    Returns:
        - caption: Image description
        - genre: Audio genre classification
        - label_block: Combined label string
    """
    try:
        # === Caption Image ===
        image_bytes = await image.read()
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        
        inputs = llava_proc(
            images=img, 
            text="Describe this image.", 
            return_tensors="pt"
        ).to(DEVICE)
        
        caption_ids = llava_model.generate(**inputs, max_new_tokens=60)
        caption = llava_proc.decode(caption_ids[0], skip_special_tokens=True)

        # === Classify Audio ===
        audio_bytes = await audio.read()
        waveform, sr = torchaudio.load(io.BytesIO(audio_bytes))
        waveform = torchaudio.transforms.Resample(sr, 16000)(waveform)
        
        input_audio = audio_proc(
            waveform.squeeze().numpy(), 
            sampling_rate=16000, 
            return_tensors="pt"
        ).input_values.to(DEVICE)

        if classifier:
            with torch.no_grad():
                features = audio_model(input_audio).last_hidden_state.mean(dim=1)
                logits = classifier(features)
                pred = torch.argmax(logits, dim=1).cpu().item()
                genre = label_encoder.inverse_transform([pred])[0]
        else:
            genre = "unknown (model not trained)"

        return JSONResponse(content={
            "caption": caption,
            "genre": genre,
            "label_block": f"{genre} · {caption}",
            "device": DEVICE
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/caption")
async def caption_only(
    image: UploadFile = File(...),
    prompt: Optional[str] = "Describe this image."
):
    """Image captioning only"""
    try:
        image_bytes = await image.read()
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        
        inputs = llava_proc(images=img, text=prompt, return_tensors="pt").to(DEVICE)
        output = llava_model.generate(**inputs, max_new_tokens=60)
        result = llava_proc.decode(output[0], skip_special_tokens=True)
        
        return {"caption": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/classify")
async def classify_only(audio: UploadFile = File(...)):
    """Audio classification only"""
    if not classifier:
        return {"genre": "Model not trained yet"}
    
    try:
        audio_bytes = await audio.read()
        waveform, sr = torchaudio.load(io.BytesIO(audio_bytes))
        waveform = torchaudio.transforms.Resample(sr, 16000)(waveform)
        
        inputs = audio_proc(
            waveform.squeeze().numpy(), 
            sampling_rate=16000, 
            return_tensors="pt"
        ).input_values.to(DEVICE)

        with torch.no_grad():
            features = audio_model(inputs).last_hidden_state.mean(dim=1)
            logits = classifier(features)
            pred = torch.argmax(logits, dim=1).cpu().item()
            genre = label_encoder.inverse_transform([pred])[0]

        return {"genre": genre}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# === RUN ===
if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Starting MixBot API on http://127.0.0.1:8010")
    print("📖 Docs at http://127.0.0.1:8010/docs")
    uvicorn.run(app, host="127.0.0.1", port=8010)
