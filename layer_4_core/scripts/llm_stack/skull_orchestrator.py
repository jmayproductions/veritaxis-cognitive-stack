"""
MaySkull Skull Orchestrator - Core Task Router
Routes multimodal tasks to appropriate models from registry
"""
import json
import torch
from pathlib import Path
from typing import Any, Dict, Optional
from datetime import datetime

try:
    from transformers import (
        LlavaProcessor, LlavaForConditionalGeneration,
        Wav2Vec2Processor, Wav2Vec2Model
    )
    from peft import PeftModel
except ImportError:
    print("⚠️  Optional dependencies not installed")
    print("Install with: pip install transformers peft torch")

MAYSKULL_ROOT = Path(__file__).parent.parent.parent
REGISTRY_PATH = MAYSKULL_ROOT / "scripts" / "llm_stack" / "model_registry.json"
MEMORY_PATH = MAYSKULL_ROOT / "scripts" / "llm_stack" / "agent_memory.json"


class SkullOrchestrator:
    """
    MaySkull task orchestrator and model router
    Dynamically loads models from registry and routes inference requests
    """
    
    def __init__(self, registry_path: Optional[Path] = None):
        self.registry_path = registry_path or REGISTRY_PATH
        
        if not self.registry_path.exists():
            raise FileNotFoundError(f"Model registry not found: {self.registry_path}")
        
        with open(self.registry_path) as f:
            self.registry = json.load(f)
        
        self.models = {}  # Lazy-loaded model cache
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        print(f"🧠 SkullOrchestrator initialized")
        print(f"📋 Loaded {len(self.registry)} model configs")
        print(f"⚡ Device: {self.device}")

    def route(self, task_type: str, input_data: Any, **kwargs) -> Any:
        """
        Route task to appropriate model handler
        
        Args:
            task_type: One of 'image_caption', 'audio_classify', 'text_rag', 'speech_to_text'
            input_data: Task-specific input (image, audio, text, etc.)
            **kwargs: Additional task parameters
            
        Returns:
            Task output (caption, classification, response, etc.)
        """
        handlers = {
            "image_caption": self._run_caption,
            "audio_classify": self._run_genre,
            "text_rag": self._run_rag,
            "speech_to_text": self._run_transcription
        }
        
        if task_type not in handlers:
            raise ValueError(f"Unknown task_type: {task_type}. Available: {list(handlers.keys())}")
        
        result = handlers[task_type](input_data, **kwargs)
        
        # Log to memory
        self._save_to_memory(task_type, input_data, result)
        
        return result

    def _run_caption(self, image, **kwargs):
        """Image captioning via LLaVA"""
        cfg = self.registry["llava_captioner"]
        
        if "llava" not in self.models:
            print(f"📦 Loading LLaVA model...")
            self.models["llava"] = {
                "proc": LlavaProcessor.from_pretrained(cfg["model_path"]),
                "model": LlavaForConditionalGeneration.from_pretrained(
                    cfg["model_path"]
                ).to(self.device).eval()
            }
        
        proc = self.models["llava"]["proc"]
        model = self.models["llava"]["model"]
        
        prompt = kwargs.get("prompt", "Describe this image.")
        max_tokens = kwargs.get("max_tokens", 60)
        
        inputs = proc(images=image, text=prompt, return_tensors="pt").to(self.device)
        output = model.generate(**inputs, max_new_tokens=max_tokens)
        
        return proc.decode(output[0], skip_special_tokens=True)

    def _run_genre(self, waveform, **kwargs):
        """Audio genre classification via LoRA-tuned wav2vec2"""
        cfg = self.registry["audio_genre_lora"]
        
        if "audio" not in self.models:
            print(f"📦 Loading audio classifier...")
            base = Wav2Vec2Model.from_pretrained(cfg["base_model"]).to(self.device)
            model = PeftModel.from_pretrained(base, cfg["model_path"]).to(self.device).eval()
            
            # Load classifier head
            checkpoint = torch.load(cfg["model_path"], map_location=self.device)
            num_classes = len(cfg["labels"])
            classifier = torch.nn.Linear(base.config.hidden_size, num_classes).to(self.device)
            classifier.load_state_dict(checkpoint["classifier"])
            classifier.eval()
            
            self.models["audio"] = {
                "proc": Wav2Vec2Processor.from_pretrained(cfg["base_model"]),
                "model": model,
                "clf": classifier,
                "labels": cfg["labels"]
            }
        
        m = self.models["audio"]
        inputs = m["proc"](
            waveform, 
            sampling_rate=16000, 
            return_tensors="pt"
        ).input_values.to(self.device)
        
        with torch.no_grad():
            features = m["model"](inputs).last_hidden_state.mean(dim=1)
            logits = m["clf"](features)
            pred_idx = torch.argmax(logits, dim=1).cpu().item()
        
        return m["labels"][pred_idx]

    def _run_rag(self, query: str, **kwargs):
        """Text RAG query via Ollama/LangChain (stub)"""
        cfg = self.registry["ollama_llama2"]
        
        # Placeholder - requires LangChain + FAISS setup
        print(f"⚠️  RAG not yet implemented")
        print(f"Query: {query}")
        print(f"Endpoint: {cfg['endpoint']}")
        
        return f"[RAG stub] Query received: {query}"

    def _run_transcription(self, audio, **kwargs):
        """Speech-to-text via Whisper"""
        cfg = self.registry["whisper_base"]
        
        if "whisper" not in self.models:
            print(f"📦 Loading Whisper model...")
            from transformers import WhisperProcessor, WhisperForConditionalGeneration
            
            self.models["whisper"] = {
                "proc": WhisperProcessor.from_pretrained(cfg["model_path"]),
                "model": WhisperForConditionalGeneration.from_pretrained(
                    cfg["model_path"]
                ).to(self.device).eval()
            }
        
        proc = self.models["whisper"]["proc"]
        model = self.models["whisper"]["model"]
        
        inputs = proc(audio, sampling_rate=16000, return_tensors="pt").to(self.device)
        output = model.generate(**inputs)
        
        return proc.batch_decode(output, skip_special_tokens=True)[0]

    def _save_to_memory(self, task: str, input_data: Any, output: Any):
        """Log inference run to agent memory"""
        try:
            if MEMORY_PATH.exists():
                with open(MEMORY_PATH) as f:
                    memory = json.load(f)
            else:
                memory = {"runs": [], "metadata": {}}
            
            memory["runs"].append({
                "timestamp": datetime.now().isoformat(),
                "task": task,
                "input": str(input_data)[:100],  # Truncate
                "output": str(output)[:300],
                "device": self.device
            })
            
            # Keep last 1000 runs
            memory["runs"] = memory["runs"][-1000:]
            
            with open(MEMORY_PATH, "w") as f:
                json.dump(memory, f, indent=2)
        except Exception as e:
            print(f"⚠️  Memory save failed: {e}")

    def list_models(self):
        """List all available models"""
        print("\n📋 Available Models:")
        for name, cfg in self.registry.items():
            print(f"  • {name} ({cfg['type']}): {cfg.get('description', 'N/A')}")


# Example usage
if __name__ == "__main__":
    orchestrator = SkullOrchestrator()
    orchestrator.list_models()
    
    print("\n✅ Orchestrator ready for routing")
    print("Usage:")
    print("  result = orchestrator.route('image_caption', image)")
    print("  result = orchestrator.route('audio_classify', waveform)")
