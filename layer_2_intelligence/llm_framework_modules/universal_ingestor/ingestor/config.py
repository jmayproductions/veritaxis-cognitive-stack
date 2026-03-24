"""
Universal Ingestor - Configuration Management

Pydantic models for configuration validation and management.
"""

from pathlib import Path
from typing import Dict, List, Literal, Optional, Union, Any
from pydantic import BaseModel, Field, validator, model_validator
import yaml
import logging

logger = logging.getLogger(__name__)


class InputConfig(BaseModel):
    """Input configuration settings."""
    
    base_path: str = "./input_data"
    include_patterns: List[str] = Field(default_factory=lambda: [
        "**/*.pdf", "**/*.png", "**/*.jpg", "**/*.jpeg", "**/*.webp",
        "**/*.gif", "**/*.bmp", "**/*.tiff", "**/*.mp4", "**/*.webm",
        "**/*.avi", "**/*.mov", "**/*.txt", "**/*.md", "**/*.py",
        "**/*.js", "**/*.html", "**/*.csv", "**/*.json"
    ])
    exclude_patterns: List[str] = Field(default_factory=lambda: [
        "**/.*", "**/__pycache__/**", "**/node_modules/**",
        "**/.git/**", "**/temp/**", "**/tmp/**"
    ])
    max_file_size: int = 524288000  # 500MB
    min_file_size: int = 100


class OutputConfig(BaseModel):
    """Output configuration settings."""
    
    base_path: str = "./output"
    vectors: str = "vectors"
    metadata: str = "metadata"
    extracted_text: str = "extracted_text"
    extracted_images: str = "extracted_images"
    logs: str = "logs"
    checkpoints: str = "checkpoints"
    text_format: Literal["txt", "json", "jsonl"] = "txt"
    metadata_format: Literal["json", "csv", "parquet"] = "json"
    vector_format: Literal["faiss", "hdf5", "npy"] = "faiss"


class ProcessingConfig(BaseModel):
    """Processing configuration settings."""
    
    mode: Literal["fast", "balanced", "full", "custom"] = "balanced"
    max_workers: Optional[int] = 4
    chunk_size: int = 100
    max_memory_usage: float = Field(0.8, ge=0.1, le=1.0)
    garbage_collect_interval: int = 1000
    checkpoint_interval: int = 500
    resume_on_restart: bool = True
    use_gpu: bool = True
    gpu_batch_size: int = 32
    gpu_memory_fraction: float = Field(0.7, ge=0.1, le=1.0)


class ImagePreprocessingConfig(BaseModel):
    """Image preprocessing configuration."""
    
    auto_rotate: bool = True
    deskew: bool = True
    deskew_angle_threshold: float = 1.0
    denoise: bool = True
    denoise_strength: int = Field(3, ge=1, le=10)
    upscale_small_images: bool = True
    min_resolution: int = 300
    max_resolution: int = 2400
    auto_contrast: bool = True
    auto_white_balance: bool = True
    convert_to_rgb: bool = True
    preserve_original: bool = False


class VideoPreprocessingConfig(BaseModel):
    """Video preprocessing configuration."""
    
    extract_keyframes_only: bool = True
    frame_sample_rate: float = 1.0
    max_frames_per_video: int = 1000
    deduplicate_frames: bool = True
    similarity_threshold: float = Field(0.95, ge=0.0, le=1.0)
    min_frame_resolution: int = 240
    max_frame_resolution: int = 1080


class PreprocessingConfig(BaseModel):
    """Preprocessing configuration settings."""
    
    image: ImagePreprocessingConfig = Field(default_factory=ImagePreprocessingConfig)
    video: VideoPreprocessingConfig = Field(default_factory=VideoPreprocessingConfig)


class TesseractConfig(BaseModel):
    """Tesseract OCR configuration."""
    
    path: str = "tesseract"
    language: str = "eng"
    oem: int = Field(3, ge=0, le=3)
    psm: int = Field(6, ge=0, le=13)
    config: str = "--dpi 300"
    min_confidence: int = Field(30, ge=0, le=100)
    word_confidence_threshold: int = Field(50, ge=0, le=100)


class PaddleOCRConfig(BaseModel):
    """PaddleOCR configuration."""
    
    use_angle_cls: bool = True
    lang: str = "en"
    use_gpu: bool = True
    precision: Literal["fp16", "fp32"] = "fp16"


class TableExtractionConfig(BaseModel):
    """Table extraction configuration."""
    
    enabled: bool = True
    method: Literal["layout_analysis", "line_detection"] = "layout_analysis"
    min_table_confidence: float = Field(0.7, ge=0.0, le=1.0)
    preserve_formatting: bool = True
    output_format: Literal["csv", "json", "html"] = "csv"


class CodeDetectionConfig(BaseModel):
    """Code detection configuration."""
    
    enabled: bool = True
    languages: List[str] = Field(default_factory=lambda: [
        "python", "javascript", "java", "cpp", "sql"
    ])
    min_code_confidence: float = Field(0.6, ge=0.0, le=1.0)


class OCRConfig(BaseModel):
    """OCR configuration settings."""
    
    primary_engine: Literal["tesseract", "paddleocr"] = "tesseract"
    fallback_engine: Optional[Literal["tesseract", "paddleocr"]] = "paddleocr"
    tesseract: TesseractConfig = Field(default_factory=TesseractConfig)
    paddleocr: PaddleOCRConfig = Field(default_factory=PaddleOCRConfig)
    table_extraction: TableExtractionConfig = Field(default_factory=TableExtractionConfig)
    code_detection: CodeDetectionConfig = Field(default_factory=CodeDetectionConfig)


class NERConfig(BaseModel):
    """Named Entity Recognition configuration."""
    
    enabled: bool = True
    model: str = "en_core_web_sm"
    extract_entities: List[str] = Field(default_factory=lambda: [
        "PERSON", "ORG", "GPE", "DATE", "MONEY", "PRODUCT"
    ])


class LanguageConfig(BaseModel):
    """Language detection and translation configuration."""
    
    detect_language: bool = True
    translate_to_english: bool = False
    confidence_threshold: float = Field(0.8, ge=0.0, le=1.0)


class KeyphrasesConfig(BaseModel):
    """Keyphrase extraction configuration."""
    
    enabled: bool = True
    method: Literal["tfidf", "textrank", "yake"] = "tfidf"
    max_keyphrases: int = 20
    min_keyphrase_length: int = 2


class TopicsConfig(BaseModel):
    """Topic modeling configuration."""
    
    enabled: bool = False
    num_topics: int = 10
    method: Literal["lda", "nmf"] = "lda"


class ObjectDetectionConfig(BaseModel):
    """Object detection configuration."""
    
    enabled: bool = True
    model: Literal["yolo", "detectron2"] = "yolo"
    confidence_threshold: float = Field(0.5, ge=0.0, le=1.0)


class CaptioningConfig(BaseModel):
    """Image captioning configuration."""
    
    enabled: bool = True
    model: Literal["blip", "clip"] = "blip"
    max_caption_length: int = 200


class NSFWDetectionConfig(BaseModel):
    """NSFW detection configuration."""
    
    enabled: bool = True
    threshold: float = Field(0.7, ge=0.0, le=1.0)


class ImageAnalysisConfig(BaseModel):
    """Image analysis configuration."""
    
    enabled: bool = True
    object_detection: ObjectDetectionConfig = Field(default_factory=ObjectDetectionConfig)
    captioning: CaptioningConfig = Field(default_factory=CaptioningConfig)
    nsfw_detection: NSFWDetectionConfig = Field(default_factory=NSFWDetectionConfig)


class AIEnrichmentConfig(BaseModel):
    """AI enrichment configuration settings."""
    
    enabled: bool = True
    ner: NERConfig = Field(default_factory=NERConfig)
    language: LanguageConfig = Field(default_factory=LanguageConfig)
    keyphrases: KeyphrasesConfig = Field(default_factory=KeyphrasesConfig)
    topics: TopicsConfig = Field(default_factory=TopicsConfig)
    image_analysis: ImageAnalysisConfig = Field(default_factory=ImageAnalysisConfig)


class PIIDetectionConfig(BaseModel):
    """PII/PHI detection configuration."""
    
    enabled: bool = True
    types: List[str] = Field(default_factory=lambda: [
        "email", "phone", "ssn", "credit_card", "ip_address"
    ])
    action: Literal["mask", "remove", "log_only"] = "mask"


class ContentFilterConfig(BaseModel):
    """Content filtering configuration."""
    
    nsfw_filter: bool = True
    nsfw_threshold: float = Field(0.8, ge=0.0, le=1.0)
    toxicity_filter: bool = False
    toxicity_threshold: float = Field(0.7, ge=0.0, le=1.0)


class CopyrightConfig(BaseModel):
    """Copyright detection configuration."""
    
    watermark_detection: bool = True
    copyright_text_patterns: List[str] = Field(default_factory=lambda: [
        "copyright", "©", "all rights reserved", "proprietary"
    ])


class GovernanceConfig(BaseModel):
    """Data governance configuration."""
    
    log_all_processing: bool = True
    retain_original_metadata: bool = True
    audit_trail: bool = True


class SafetyConfig(BaseModel):
    """Safety and governance configuration settings."""
    
    pii_detection: PIIDetectionConfig = Field(default_factory=PIIDetectionConfig)
    content_filter: ContentFilterConfig = Field(default_factory=ContentFilterConfig)
    copyright: CopyrightConfig = Field(default_factory=CopyrightConfig)
    governance: GovernanceConfig = Field(default_factory=GovernanceConfig)


class ChunkingConfig(BaseModel):
    """Text chunking configuration."""
    
    strategy: Literal["recursive", "sentence", "semantic"] = "recursive"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    min_chunk_size: int = 50
    respect_document_boundaries: bool = True
    respect_section_boundaries: bool = True


class VectorizationConfig(BaseModel):
    """Vectorization configuration."""
    
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_sequence_length: int = 512
    normalize_embeddings: bool = True
    batch_size: int = 32
    device: Literal["auto", "cpu", "cuda"] = "auto"


class FAISSConfig(BaseModel):
    """FAISS configuration."""
    
    index_type: str = "IndexFlatIP"
    nlist: int = 100
    m: int = 16
    ef_construction: int = 200
    ef_search: int = 100
    metric: Literal["inner_product", "l2"] = "inner_product"


class VectorDBConfig(BaseModel):
    """Vector database configuration."""
    
    type: Literal["faiss", "chroma", "pinecone"] = "faiss"
    faiss: FAISSConfig = Field(default_factory=FAISSConfig)


class SQLiteConfig(BaseModel):
    """SQLite configuration."""
    
    path: str = "./output/metadata/documents.db"


class MongoDBConfig(BaseModel):
    """MongoDB configuration."""
    
    uri: str = "mongodb://localhost:27017"
    database: str = "universal_ingestor"
    collection: str = "documents"


class MetadataDBConfig(BaseModel):
    """Metadata database configuration."""
    
    type: Literal["sqlite", "mongodb", "postgresql"] = "sqlite"
    sqlite: SQLiteConfig = Field(default_factory=SQLiteConfig)
    mongodb: MongoDBConfig = Field(default_factory=MongoDBConfig)


class DeduplicationConfig(BaseModel):
    """Deduplication configuration."""
    
    enabled: bool = True
    method: Literal["content_hash", "fuzzy_hash", "embedding_similarity"] = "content_hash"
    similarity_threshold: float = Field(0.95, ge=0.0, le=1.0)
    hash_algorithm: Literal["sha256", "md5", "xxhash"] = "sha256"


class StorageConfig(BaseModel):
    """Storage configuration settings."""
    
    vector_db: VectorDBConfig = Field(default_factory=VectorDBConfig)
    metadata_db: MetadataDBConfig = Field(default_factory=MetadataDBConfig)
    deduplication: DeduplicationConfig = Field(default_factory=DeduplicationConfig)


class LoggingConfig(BaseModel):
    """Logging configuration."""
    
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_logging: bool = True
    log_directory: str = "./output/logs"
    max_log_size: int = 104857600  # 100MB
    backup_count: int = 5
    console_logging: bool = True
    rich_console: bool = True
    progress_bar: bool = True
    progress_detail_level: Literal["minimal", "normal", "detailed"] = "normal"


class MonitoringConfig(BaseModel):
    """Monitoring configuration."""
    
    track_performance: bool = True
    profile_memory: bool = True
    profile_cpu: bool = True
    collect_stats: bool = True
    stats_interval: int = 100
    health_checks: bool = True
    disk_space_threshold: float = Field(0.1, ge=0.0, le=1.0)
    memory_threshold: float = Field(0.9, ge=0.0, le=1.0)


class ProfileConfig(BaseModel):
    """Processing profile configuration."""
    
    description: str
    ocr: Optional[Dict[str, Any]] = None
    ai_enrichment: Optional[Dict[str, Any]] = None
    preprocessing: Optional[Dict[str, Any]] = None
    chunking: Optional[Dict[str, Any]] = None
    processing: Optional[Dict[str, Any]] = None


class UniversalIngestorConfig(BaseModel):
    """Main configuration model for Universal Ingestor."""
    
    input: InputConfig = Field(default_factory=InputConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    processing: ProcessingConfig = Field(default_factory=ProcessingConfig)
    preprocessing: PreprocessingConfig = Field(default_factory=PreprocessingConfig)
    ocr: OCRConfig = Field(default_factory=OCRConfig)
    ai_enrichment: AIEnrichmentConfig = Field(default_factory=AIEnrichmentConfig)
    safety: SafetyConfig = Field(default_factory=SafetyConfig)
    chunking: ChunkingConfig = Field(default_factory=ChunkingConfig)
    vectorization: VectorizationConfig = Field(default_factory=VectorizationConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    profiles: Dict[str, ProfileConfig] = Field(default_factory=dict)
    
    @validator("processing", always=True)
    def validate_processing_mode(cls, v, values):
        """Validate processing mode and apply profile if needed."""
        if v.mode in ["fast", "balanced", "full"] and "profiles" in values:
            profile = values["profiles"].get(v.mode)
            if profile:
                logger.info(f"Applying {v.mode} profile: {profile.description}")
        return v
    
    @model_validator(mode='after')
    def validate_paths(self):
        """Validate that paths exist or can be created."""
        if not Path(self.input.base_path).exists():
            logger.warning(f"Input path does not exist: {self.input.base_path}")
        
        output_path = Path(self.output.base_path)
        try:
            output_path.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            logger.error(f"Cannot create output directory: {e}")
        
        return self


def load_config(config_path: Union[str, Path] = "config.yaml") -> UniversalIngestorConfig:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Validated configuration object
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config validation fails
    """
    config_path = Path(config_path)
    
    if not config_path.exists():
        logger.warning(f"Config file not found: {config_path}, using defaults")
        return UniversalIngestorConfig()
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
        
        # Handle profiles separately due to their dynamic nature
        if "profiles" in config_data:
            profiles = {}
            for name, profile_data in config_data["profiles"].items():
                profiles[name] = ProfileConfig(
                    description=profile_data.get("description", f"{name} profile"),
                    **{k: v for k, v in profile_data.items() if k != "description"}
                )
            config_data["profiles"] = profiles
        
        config = UniversalIngestorConfig(**config_data)
        logger.info(f"Loaded configuration from {config_path}")
        return config
        
    except Exception as e:
        logger.error(f"Error loading config from {config_path}: {e}")
        raise ValueError(f"Invalid configuration: {e}")


def save_config(config: UniversalIngestorConfig, config_path: Union[str, Path] = "config.yaml") -> None:
    """
    Save configuration to YAML file.
    
    Args:
        config: Configuration object to save
        config_path: Path where to save the configuration
    """
    config_path = Path(config_path)
    
    try:
        # Convert to dict and handle profiles
        config_dict = config.dict()
        
        # Convert profile objects to dictionaries
        if "profiles" in config_dict:
            profiles_dict = {}
            for name, profile in config_dict["profiles"].items():
                if isinstance(profile, ProfileConfig):
                    profiles_dict[name] = profile.dict()
                else:
                    profiles_dict[name] = profile
            config_dict["profiles"] = profiles_dict
        
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)
        
        logger.info(f"Saved configuration to {config_path}")
        
    except Exception as e:
        logger.error(f"Error saving config to {config_path}: {e}")
        raise


def apply_profile(config: UniversalIngestorConfig, profile_name: str) -> UniversalIngestorConfig:
    """
    Apply a processing profile to the configuration.
    
    Args:
        config: Base configuration
        profile_name: Name of profile to apply
        
    Returns:
        Updated configuration with profile applied
    """
    if profile_name not in config.profiles:
        logger.warning(f"Profile '{profile_name}' not found, using base config")
        return config
    
    profile = config.profiles[profile_name]
    logger.info(f"Applying profile '{profile_name}': {profile.description}")
    
    # Create a new config by updating with profile settings
    config_dict = config.dict()
    
    # Apply profile overrides
    for section, overrides in profile.dict().items():
        if section == "description" or overrides is None:
            continue
        
        if section in config_dict:
            # Deep merge the overrides
            config_dict[section].update(overrides)
        else:
            config_dict[section] = overrides
    
    return UniversalIngestorConfig(**config_dict)


if __name__ == "__main__":
    # Test configuration loading
    try:
        config = load_config()
        print("✅ Configuration loaded successfully")
        print(f"Processing mode: {config.processing.mode}")
        print(f"OCR engine: {config.ocr.primary_engine}")
        print(f"AI enrichment: {config.ai_enrichment.enabled}")
        
        # Test profile application
        if "fast" in config.profiles:
            fast_config = apply_profile(config, "fast")
            print(f"Fast profile AI enrichment: {fast_config.ai_enrichment.enabled}")
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")