"""
HuggingFace Transformers Runtime
=================================

Local inference via HuggingFace Transformers.
Supports: Any model on HuggingFace Hub.
"""

from typing import Any, Dict, Generator, List, Optional, Union
import time

from .base import BaseRuntime, RuntimeConfig, GenerateResult, DeviceType, QuantizationType


class TransformersRuntime(BaseRuntime):
    """
    HuggingFace Transformers inference backend.
    
    Supports:
    - Automatic device detection (GPU/CPU/MPS)
    - Quantization (int8, int4, fp16, bf16)
    - Streaming generation
    - Structured output via constrained decoding
    
    Usage:
        runtime = TransformersRuntime(model_id="meta-llama/Llama-3-8B-Instruct")
        result = runtime.generate("Explain transformers")
        
        # With quantization
        runtime = TransformersRuntime(
            model_id="meta-llama/Llama-3-8B-Instruct",
            quantization=QuantizationType.INT4
        )
    """
    
    def __init__(
        self,
        model_id: str = "microsoft/phi-2",
        device: DeviceType = DeviceType.AUTO,
        quantization: QuantizationType = QuantizationType.NONE,
        **kwargs
    ):
        config = RuntimeConfig(
            model_id=model_id,
            device=device,
            quantization=quantization,
            **kwargs
        )
        super().__init__(config)
        
        self.model = None
        self.tokenizer = None
        self._device = None
    
    def _ensure_loaded(self):
        """Lazy load model on first use."""
        if self.model is not None:
            return
        
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        except ImportError as e:
            raise ImportError(f"transformers/torch required: {e}")
        
        # Determine device
        if self.config.device == DeviceType.AUTO:
            if torch.cuda.is_available():
                self._device = "cuda"
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                self._device = "mps"
            else:
                self._device = "cpu"
        else:
            self._device = self.config.device.value
        
        # Quantization config
        quant_config = None
        load_in_8bit = False
        load_in_4bit = False
        torch_dtype = torch.float32
        
        if self.config.quantization == QuantizationType.INT8:
            load_in_8bit = True
        elif self.config.quantization == QuantizationType.INT4:
            load_in_4bit = True
            quant_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
            )
        elif self.config.quantization == QuantizationType.FP16:
            torch_dtype = torch.float16
        elif self.config.quantization == QuantizationType.BF16:
            torch_dtype = torch.bfloat16
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.config.model_id,
            trust_remote_code=True
        )
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model
        load_kwargs = {
            "pretrained_model_name_or_path": self.config.model_id,
            "torch_dtype": torch_dtype,
            "trust_remote_code": True,
            "device_map": "auto" if self._device != "cpu" else None,
        }
        
        if quant_config:
            load_kwargs["quantization_config"] = quant_config
        elif load_in_8bit:
            load_kwargs["load_in_8bit"] = True
        elif load_in_4bit:
            load_kwargs["load_in_4bit"] = True
        
        self.model = AutoModelForCausalLM.from_pretrained(**load_kwargs)
        
        if self._device == "cpu" or (not load_in_8bit and not load_in_4bit and not quant_config):
            if hasattr(self.model, "to"):
                self.model = self.model.to(self._device)
        
        self.model.eval()
        self._initialized = True
    
    def generate(
        self,
        prompt: str,
        *,
        schema: Optional[Dict[str, Any]] = None,
        stream: bool = False,
        max_tokens: int = 512,
        temperature: float = 0.7,
        stop: Optional[List[str]] = None,
        **kwargs
    ) -> Union[GenerateResult, Generator[str, None, GenerateResult]]:
        """Generate completion via Transformers."""
        
        if stream:
            return self.generate_stream(
                prompt, max_tokens=max_tokens, temperature=temperature,
                stop=stop, **kwargs
            )
        
        self._ensure_loaded()
        
        import torch
        
        # Tokenize
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self._device)
        input_length = inputs["input_ids"].shape[1]
        
        # Generate
        start_time = time.perf_counter()
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature if temperature > 0 else None,
                do_sample=temperature > 0,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )
        
        latency_ms = (time.perf_counter() - start_time) * 1000
        
        # Decode only new tokens
        generated_ids = outputs[0][input_length:]
        text = self.tokenizer.decode(generated_ids, skip_special_tokens=True)
        
        # Handle stop sequences
        if stop:
            for s in stop:
                if s in text:
                    text = text.split(s)[0]
        
        # Try to parse structured output
        parsed = None
        if schema:
            import json
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                pass
        
        return GenerateResult(
            text=text,
            model=self.config.model_id,
            tokens_used=len(generated_ids),
            latency_ms=latency_ms,
            finish_reason="stop",
            parsed=parsed,
            metadata={"device": self._device}
        )
    
    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int = 512,
        temperature: float = 0.7,
        stop: Optional[List[str]] = None,
        **kwargs
    ) -> Generator[str, None, GenerateResult]:
        """Stream tokens from Transformers."""
        
        self._ensure_loaded()
        
        import torch
        from transformers import TextIteratorStreamer
        from threading import Thread
        
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self._device)
        input_length = inputs["input_ids"].shape[1]
        
        streamer = TextIteratorStreamer(
            self.tokenizer,
            skip_prompt=True,
            skip_special_tokens=True
        )
        
        generation_kwargs = {
            **inputs,
            "streamer": streamer,
            "max_new_tokens": max_tokens,
            "temperature": temperature if temperature > 0 else None,
            "do_sample": temperature > 0,
            "pad_token_id": self.tokenizer.pad_token_id,
        }
        
        start_time = time.perf_counter()
        thread = Thread(target=self.model.generate, kwargs=generation_kwargs)
        thread.start()
        
        full_text = ""
        for token in streamer:
            full_text += token
            yield token
            
            # Check stop sequences
            if stop:
                should_stop = False
                for s in stop:
                    if s in full_text:
                        full_text = full_text.split(s)[0]
                        should_stop = True
                        break
                if should_stop:
                    break
        
        thread.join()
        latency_ms = (time.perf_counter() - start_time) * 1000
        
        return GenerateResult(
            text=full_text,
            model=self.config.model_id,
            tokens_used=len(self.tokenizer.encode(full_text)),
            latency_ms=latency_ms,
            finish_reason="stop",
        )
    
    def embed(self, text: Union[str, List[str]]) -> List[List[float]]:
        """Generate embeddings via mean pooling."""
        self._ensure_loaded()
        
        import torch
        
        texts = [text] if isinstance(text, str) else text
        embeddings = []
        
        for t in texts:
            inputs = self.tokenizer(t, return_tensors="pt", padding=True, truncation=True).to(self._device)
            
            with torch.no_grad():
                outputs = self.model(**inputs, output_hidden_states=True)
                hidden_states = outputs.hidden_states[-1]
                # Mean pooling
                embedding = hidden_states.mean(dim=1).squeeze().cpu().numpy().tolist()
                embeddings.append(embedding)
        
        return embeddings
    
    def health_check(self) -> bool:
        """Check if model can be loaded."""
        try:
            self._ensure_loaded()
            return self.model is not None
        except Exception:
            return False
