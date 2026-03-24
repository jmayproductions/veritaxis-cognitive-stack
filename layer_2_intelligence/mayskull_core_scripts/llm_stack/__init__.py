"""
MaySkull LLM Stack
===================

Complete local-first multimodal LLM inference framework.

Architecture:
- runtime/      → Unified inference across backends (Ollama, HF, OpenAI, vLLM)
- registry/     → Model capability registry for intelligent routing
- training/     → LoRA/QLoRA fine-tuning, DPO, reward training
- eval/         → Observability, drift detection, A/B testing
- modalities/   → First-class text, audio, vision processing

Quick Start:
    from llm_stack import generate, embed, transcribe, describe_image
    
    # Text generation
    result = generate("Explain quantum computing")
    
    # Embeddings
    vec = embed("Hello world")
    
    # Audio transcription  
    text = transcribe("speech.wav")
    
    # Vision description
    desc = describe_image("photo.jpg")

Full API:
    from llm_stack.runtime import get_runtime, RuntimeRouter
    from llm_stack.registry import CapabilityRegistry, ModelSpec
    from llm_stack.training import fine_tune, LoRATrainer
    from llm_stack.eval import EvalLoop, DriftDetector, ABTester
    from llm_stack.modalities import AudioProcessor, VisionProcessor
"""

__version__ = "1.0.0"
__author__ = "MaySkull"

# ============================================================================
# Convenience Imports
# ============================================================================

from .runtime import (
    get_runtime,
    BaseRuntime,
    RuntimeConfig,
    GenerateResult,
    RuntimeRouter,
)

from .registry import (
    CapabilityRegistry,
    ModelSpec,
    ModelCapability,
)

from .training import (
    fine_tune,
    TrainingConfig,
    TrainingResult,
    LoRATrainer,
    DatasetManager,
)

from .eval import (
    LLMTracer,
    DriftDetector,
    ABTester,
    EvalLoop,
    MetricsCollector,
)

from .modalities import (
    TextProcessor,
    AudioProcessor,
    VisionProcessor,
    ModalityRouter,
    ModalityInput,
    ModalityOutput,
    process_multimodal,
)

# ============================================================================
# High-Level API Functions
# ============================================================================

_default_runtime = None


def _get_default_runtime():
    """Get or create default runtime."""
    global _default_runtime
    if _default_runtime is None:
        _default_runtime = get_runtime("ollama")
    return _default_runtime


def generate(
    prompt: str,
    model: str = "llama3",
    stream: bool = False,
    **kwargs
) -> str:
    """
    Generate text from prompt.
    
    Args:
        prompt: Input prompt
        model: Model ID (default: llama3)
        stream: Whether to stream (returns generator if True)
        **kwargs: Additional generation parameters
    
    Returns:
        Generated text (or generator if streaming)
    
    Example:
        response = generate("Write a haiku about coding")
        print(response)
    """
    runtime = get_runtime("ollama", model_id=model)
    
    if stream:
        return runtime.generate_stream(prompt, **kwargs)
    
    result = runtime.generate(prompt, **kwargs)
    return result.text


def embed(text: str, model: str = "nomic-embed-text") -> list:
    """
    Generate embedding for text.
    
    Args:
        text: Input text
        model: Embedding model (default: nomic-embed-text)
    
    Returns:
        Embedding vector (list of floats)
    
    Example:
        vec = embed("Hello world")
        print(f"Dimension: {len(vec)}")
    """
    runtime = get_runtime("ollama", model_id=model)
    return runtime.embed(text)


def transcribe(audio_path: str, model: str = "whisper") -> str:
    """
    Transcribe audio file to text.
    
    Args:
        audio_path: Path to audio file
        model: Transcription model (default: whisper)
    
    Returns:
        Transcribed text
    
    Example:
        text = transcribe("meeting.wav")
        print(text)
    """
    processor = AudioProcessor(transcription_model=model)
    output = processor.process(ModalityInput.from_audio_file(audio_path))
    return output.text or ""


def describe_image(image_path: str, model: str = "llava") -> str:
    """
    Generate description for image.
    
    Args:
        image_path: Path to image file
        model: Vision model (default: llava)
    
    Returns:
        Image description
    
    Example:
        desc = describe_image("photo.jpg")
        print(desc)
    """
    processor = VisionProcessor(description_model=model)
    output = processor.process(ModalityInput.from_image_file(image_path))
    return output.image_description or ""


def ocr(image_path: str, engine: str = "tesseract") -> str:
    """
    Extract text from image via OCR.
    
    Args:
        image_path: Path to image file
        engine: OCR engine (tesseract, easyocr, paddleocr)
    
    Returns:
        Extracted text
    
    Example:
        text = ocr("document.png")
        print(text)
    """
    processor = VisionProcessor(ocr_model=engine)
    return processor.ocr(ModalityInput.from_image_file(image_path))


# ============================================================================
# Exports
# ============================================================================

__all__ = [
    # Version
    "__version__",
    
    # High-level API
    "generate",
    "embed", 
    "transcribe",
    "describe_image",
    "ocr",
    
    # Runtime
    "get_runtime",
    "BaseRuntime",
    "RuntimeConfig",
    "GenerateResult",
    "RuntimeRouter",
    
    # Registry
    "CapabilityRegistry",
    "ModelSpec",
    "ModelCapability",
    
    # Training
    "fine_tune",
    "TrainingConfig",
    "TrainingResult",
    "LoRATrainer",
    "DatasetManager",
    
    # Eval
    "LLMTracer",
    "DriftDetector",
    "ABTester",
    "EvalLoop",
    "MetricsCollector",
    
    # Modalities
    "TextProcessor",
    "AudioProcessor",
    "VisionProcessor",
    "ModalityRouter",
    "ModalityInput",
    "ModalityOutput",
    "process_multimodal",
]
