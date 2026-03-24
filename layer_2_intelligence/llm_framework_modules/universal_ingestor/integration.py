"""
Integration adapter for Universal Ingestor.

Provides unified interface for ingesting various data formats and sources.
"""

try:
    from .ingestor import UniversalIngestor
    from .loaders import get_loader
    HAS_CORE = True
except ImportError:
    HAS_CORE = False


class UniversalIngestorAdapter:
    """Integration adapter for universal data ingestion."""
    
    def __init__(self):
        self.ingestor = UniversalIngestor() if HAS_CORE else None
    
    def ingest(self, 
               source: str,
               format_type: str = "auto",
               config: dict = None) -> dict:
        """Ingest data from source."""
        if not HAS_CORE:
            return {"error": "Ingestor not initialized"}
        
        try:
            if config is None:
                config = {}
            
            result = {
                "source": source,
                "format": format_type,
                "status": "ingesting"
            }
            
            # Get appropriate loader
            loader = get_loader(format_type)
            if loader:
                data = loader.load(source, config)
                result.update({
                    "data": data,
                    "records": len(data) if isinstance(data, list) else 1,
                    "status": "success"
                })
            else:
                result["status"] = "error"
                result["error"] = f"No loader for format: {format_type}"
            
            return result
        except Exception as e:
            return {
                "error": str(e),
                "status": "failed",
                "source": source
            }
    
    def ingest_batch(self, sources: list, format_type: str = "auto") -> list:
        """Ingest multiple sources."""
        return [self.ingest(src, format_type) for src in sources]
    
    def supported_formats(self) -> list:
        """Get list of supported formats."""
        return [
            "pdf",
            "csv",
            "json",
            "xml",
            "parquet",
            "markdown",
            "text",
            "image",
            "video",
            "audio"
        ]
    
    def get_enrichment_pipeline(self) -> dict:
        """Get AI enrichment pipeline configuration."""
        return {
            "stages": [
                "extraction",
                "validation",
                "enrichment",
                "transformation",
                "storage"
            ],
            "features": [
                "ocr",
                "nlp",
                "entity_recognition",
                "semantic_analysis",
                "quality_assessment"
            ]
        }


def get_ingestor():
    """Get universal ingestor adapter."""
    return UniversalIngestorAdapter()
