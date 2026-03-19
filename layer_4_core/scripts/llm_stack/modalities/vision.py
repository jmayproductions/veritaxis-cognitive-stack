"""
Vision Processor
=================

First-class vision modality handling.
"""

from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path
import time
import base64
import io

from .base import BaseModalityProcessor, Modality, ModalityInput, ModalityOutput


class VisionProcessor(BaseModalityProcessor):
    """
    Process vision inputs with full support for:
    
    - Image description (LLaVA, GPT-4V)
    - Image embeddings (CLIP)
    - Object detection
    - OCR text extraction
    - Image classification
    
    Usage:
        processor = VisionProcessor()
        
        # Describe an image
        output = processor.process(ModalityInput.from_image_file("photo.jpg"))
        print(output.image_description)
        
        # Get image embedding
        embedding = processor.embed(ModalityInput.from_image_url("https://..."))
        
        # Extract text from image
        text = processor.ocr(ModalityInput.from_image_file("document.png"))
    """
    
    def __init__(
        self,
        description_model: str = "llava",
        description_runtime: str = "ollama",
        embedding_model: str = "clip",
        ocr_model: str = "tesseract",  # or "easyocr", "paddleocr"
        device: str = "auto",
    ):
        self.description_model = description_model
        self.description_runtime = description_runtime
        self.embedding_model = embedding_model
        self.ocr_model = ocr_model
        self.device = device
        
        # Lazy-loaded
        self._llava_runtime = None
        self._clip_model = None
        self._clip_processor = None
        self._ocr = None
    
    @property
    def modality(self) -> Modality:
        return Modality.VISION
    
    def is_available(self) -> bool:
        """Check if vision processing is available."""
        try:
            from PIL import Image
            return True
        except ImportError:
            return False
    
    def _load_image(self, input: ModalityInput):
        """Load image from input."""
        try:
            from PIL import Image
        except ImportError:
            raise ImportError("PIL required: pip install Pillow")
        
        if input.file_path:
            return Image.open(input.file_path)
        
        elif input.raw_bytes:
            return Image.open(io.BytesIO(input.raw_bytes))
        
        elif input.url:
            import urllib.request
            with urllib.request.urlopen(input.url) as response:
                return Image.open(io.BytesIO(response.read()))
        
        raise ValueError("Vision input must have file_path, raw_bytes, or url")
    
    def _image_to_base64(self, image) -> str:
        """Convert PIL Image to base64."""
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode()
    
    def process(
        self,
        input: ModalityInput,
        include_embedding: bool = False,
        include_ocr: bool = False,
        description_prompt: str = "Describe this image in detail.",
        **kwargs
    ) -> ModalityOutput:
        """
        Process vision input.
        
        Returns description, optional embedding, OCR, and metadata.
        """
        start = time.perf_counter()
        
        image = self._load_image(input)
        
        # Get description
        description = self._describe(image, description_prompt)
        
        # Embedding
        embedding = None
        if include_embedding:
            embedding = self._compute_embedding(image)
        
        # OCR
        ocr_text = None
        if include_ocr:
            ocr_text = self._ocr_extract(image)
        
        processing_time = (time.perf_counter() - start) * 1000
        
        return ModalityOutput(
            modality=Modality.VISION,
            text=description,
            embedding=embedding,
            image_description=description,
            ocr_text=ocr_text,
            model_used=self.description_model,
            processing_time_ms=processing_time,
            metadata={
                "width": image.width,
                "height": image.height,
                "mode": image.mode,
            }
        )
    
    def _describe(self, image, prompt: str) -> str:
        """Generate image description."""
        if self.description_runtime == "ollama":
            return self._describe_ollama(image, prompt)
        elif self.description_runtime == "transformers":
            return self._describe_transformers(image, prompt)
        elif self.description_runtime == "openai":
            return self._describe_openai(image, prompt)
        else:
            raise ValueError(f"Unknown runtime: {self.description_runtime}")
    
    def _describe_ollama(self, image, prompt: str) -> str:
        """Describe via Ollama (LLaVA)."""
        import requests
        
        base64_image = self._image_to_base64(image)
        
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": self.description_model,
                "prompt": prompt,
                "images": [base64_image],
                "stream": False,
            },
            timeout=120
        )
        
        if response.ok:
            return response.json().get("response", "")
        
        raise RuntimeError(f"Ollama vision failed: {response.text}")
    
    def _describe_transformers(self, image, prompt: str) -> str:
        """Describe via HuggingFace transformers."""
        try:
            from transformers import LlavaNextProcessor, LlavaNextForConditionalGeneration
            import torch
        except ImportError:
            raise ImportError(
                "Transformers required: pip install transformers torch"
            )
        
        if self._llava_runtime is None:
            device = self.device
            if device == "auto":
                device = "cuda" if torch.cuda.is_available() else "cpu"
            
            model_id = "llava-hf/llava-1.5-7b-hf"
            self._llava_processor = LlavaNextProcessor.from_pretrained(model_id)
            self._llava_runtime = LlavaNextForConditionalGeneration.from_pretrained(
                model_id,
                torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                device_map=device,
            )
        
        inputs = self._llava_processor(prompt, image, return_tensors="pt")
        inputs = inputs.to(self._llava_runtime.device)
        
        output = self._llava_runtime.generate(**inputs, max_new_tokens=200)
        
        return self._llava_processor.decode(output[0], skip_special_tokens=True)
    
    def _describe_openai(self, image, prompt: str) -> str:
        """Describe via OpenAI GPT-4V."""
        import requests
        import os
        
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY required")
        
        base64_image = self._image_to_base64(image)
        
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "gpt-4o",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 500,
            }
        )
        
        if response.ok:
            return response.json()["choices"][0]["message"]["content"]
        
        raise RuntimeError(f"OpenAI vision failed: {response.text}")
    
    def _compute_embedding(self, image) -> List[float]:
        """Compute image embedding via CLIP."""
        if self._clip_model is None:
            try:
                from transformers import CLIPProcessor, CLIPModel
                import torch
                
                self._clip_processor = CLIPProcessor.from_pretrained(
                    "openai/clip-vit-base-patch32"
                )
                self._clip_model = CLIPModel.from_pretrained(
                    "openai/clip-vit-base-patch32"
                )
            except ImportError:
                # Fallback: simple pixel-based embedding
                return self._simple_embedding(image)
        
        import torch
        
        inputs = self._clip_processor(images=image, return_tensors="pt")
        
        with torch.no_grad():
            outputs = self._clip_model.get_image_features(**inputs)
        
        return outputs[0].cpu().numpy().tolist()
    
    def _simple_embedding(self, image) -> List[float]:
        """Fallback: simple resized pixel embedding."""
        import numpy as np
        
        # Resize to small fixed size
        thumbnail = image.resize((16, 16)).convert("RGB")
        arr = np.array(thumbnail).flatten() / 255.0
        return arr.tolist()
    
    def _ocr_extract(self, image) -> str:
        """Extract text via OCR."""
        if self.ocr_model == "tesseract":
            return self._ocr_tesseract(image)
        elif self.ocr_model == "easyocr":
            return self._ocr_easyocr(image)
        elif self.ocr_model == "paddleocr":
            return self._ocr_paddleocr(image)
        else:
            raise ValueError(f"Unknown OCR model: {self.ocr_model}")
    
    def _ocr_tesseract(self, image) -> str:
        """OCR via Tesseract."""
        try:
            import pytesseract
            return pytesseract.image_to_string(image)
        except ImportError:
            raise ImportError("Tesseract required: pip install pytesseract")
    
    def _ocr_easyocr(self, image) -> str:
        """OCR via EasyOCR."""
        try:
            import easyocr
            import numpy as np
            
            if self._ocr is None:
                self._ocr = easyocr.Reader(['en'])
            
            result = self._ocr.readtext(np.array(image))
            return " ".join([text for _, text, _ in result])
        except ImportError:
            raise ImportError("EasyOCR required: pip install easyocr")
    
    def _ocr_paddleocr(self, image) -> str:
        """OCR via PaddleOCR."""
        try:
            from paddleocr import PaddleOCR
            import numpy as np
            
            if self._ocr is None:
                self._ocr = PaddleOCR(use_angle_cls=True, lang='en')
            
            result = self._ocr.ocr(np.array(image), cls=True)
            texts = []
            for line in result:
                if line:
                    for item in line:
                        texts.append(item[1][0])
            return " ".join(texts)
        except ImportError:
            raise ImportError("PaddleOCR required: pip install paddleocr")
    
    def embed(self, input: ModalityInput) -> List[float]:
        """Generate image embedding."""
        image = self._load_image(input)
        return self._compute_embedding(image)
    
    def to_text(self, input: ModalityInput) -> str:
        """Get image description as text."""
        output = self.process(input, include_embedding=False, include_ocr=True)
        
        # Combine description and OCR if both present
        parts = []
        if output.image_description:
            parts.append(output.image_description)
        if output.ocr_text:
            parts.append(f"[OCR: {output.ocr_text}]")
        
        return " ".join(parts)
    
    def ocr(self, input: ModalityInput) -> str:
        """Extract text from image via OCR."""
        image = self._load_image(input)
        return self._ocr_extract(image)
    
    def detect_objects(self, input: ModalityInput) -> List[Dict[str, Any]]:
        """
        Detect objects in image.
        
        Returns list of detected objects with bounding boxes.
        """
        try:
            from transformers import DetrImageProcessor, DetrForObjectDetection
            import torch
        except ImportError:
            raise ImportError(
                "Object detection requires transformers: pip install transformers torch"
            )
        
        image = self._load_image(input)
        
        processor = DetrImageProcessor.from_pretrained("facebook/detr-resnet-50")
        model = DetrForObjectDetection.from_pretrained("facebook/detr-resnet-50")
        
        inputs = processor(images=image, return_tensors="pt")
        outputs = model(**inputs)
        
        # Convert to COCO format
        target_sizes = torch.tensor([image.size[::-1]])
        results = processor.post_process_object_detection(
            outputs,
            target_sizes=target_sizes,
            threshold=0.9
        )[0]
        
        objects = []
        for score, label, box in zip(
            results["scores"],
            results["labels"],
            results["boxes"]
        ):
            objects.append({
                "label": model.config.id2label[label.item()],
                "confidence": score.item(),
                "box": {
                    "x1": box[0].item(),
                    "y1": box[1].item(),
                    "x2": box[2].item(),
                    "y2": box[3].item(),
                }
            })
        
        return objects
