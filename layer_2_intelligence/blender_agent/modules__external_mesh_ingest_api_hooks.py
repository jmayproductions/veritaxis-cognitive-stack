"""
🛡️ EXTERNAL MESH INGEST MODULE - API INTEGRATION HOOKS
========================================================

Integration hooks for external 3D generation APIs.

Supported Services:
- Meshy.ai (AI 3D generation)
- Tripo3D (Image-to-3D)
- Kaedim (Concept art to 3D)
- Generic REST API (custom endpoints)

Author: MaySkull Pipeline Security Team
Version: 1.0.0
"""

import requests
import time
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any, List
from abc import ABC, abstractmethod

from .external_mesh_ingest_schemas import (
    IngestRequest, IngestReport, SourceType, FileFormat, TargetPipeline
)
from .external_mesh_ingest_module import ExternalMeshIngestModule


# ═══════════════════════════════════════════════════════════════════════════
# BASE API HOOK
# ═══════════════════════════════════════════════════════════════════════════

class APIIngestHook(ABC):
    """
    Abstract base class for API ingestion hooks.
    
    Subclass this to add support for new 3D generation APIs.
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {api_key}"})
    
    @abstractmethod
    def fetch_mesh(self, job_id: str) -> Optional[bytes]:
        """
        Fetch mesh data from API.
        
        Returns:
            Raw mesh file bytes, or None if fetch failed
        """
        pass
    
    @abstractmethod
    def get_file_format(self, job_id: str) -> FileFormat:
        """Get the expected file format for this job."""
        pass
    
    def ingest(self, job_id: str, target_pipeline: TargetPipeline = TargetPipeline.GENERIC,
               **ingest_kwargs) -> IngestReport:
        """
        Fetch mesh from API and ingest into Blender.
        
        This is the main entry point for API-based ingestion.
        """
        # Fetch mesh data
        mesh_data = self.fetch_mesh(job_id)
        if not mesh_data:
            # Create failed report
            report = IngestReport()
            report.source_type = SourceType.API
            report.source_identifier = f"{self.__class__.__name__}_{job_id}"
            report.rejection_reason = "Failed to fetch mesh from API"
            report.pipeline_ready = False
            return report
        
        # Save to temporary file
        file_format = self.get_file_format(job_id)
        temp_file = self._save_to_temp(mesh_data, file_format)
        
        # Create ingest request
        request = IngestRequest(
            source_type=SourceType.API,
            source_identifier=f"{self.__class__.__name__}_{job_id}",
            file_format=file_format,
            file_path=str(temp_file),
            file_data=mesh_data,
            target_pipeline=target_pipeline,
            **ingest_kwargs
        )
        
        # Run ingestion
        report = ExternalMeshIngestModule.ingest(request)
        
        # Clean up temp file
        try:
            temp_file.unlink()
        except:
            pass
        
        return report
    
    def _save_to_temp(self, data: bytes, format: FileFormat) -> Path:
        """Save mesh data to temporary file."""
        suffix = f".{format.value}"
        temp_file = Path(tempfile.mktemp(suffix=suffix))
        temp_file.write_bytes(data)
        return temp_file


# ═══════════════════════════════════════════════════════════════════════════
# MESHY.AI INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════

class MeshyIngestHook(APIIngestHook):
    """
    Integration hook for Meshy.ai API.
    
    Meshy.ai provides text-to-3D and image-to-3D generation.
    API Docs: https://docs.meshy.ai/
    
    Usage:
        hook = MeshyIngestHook(api_key="your_api_key")
        report = hook.ingest(job_id="meshy_job_123")
    """
    
    BASE_URL = "https://api.meshy.ai/v1"
    
    def fetch_mesh(self, job_id: str) -> Optional[bytes]:
        """
        Fetch mesh from Meshy.ai.
        
        Workflow:
        1. Check job status
        2. If completed, get download URL
        3. Download GLB file
        """
        try:
            # Check task status
            status_url = f"{self.BASE_URL}/text-to-3d/{job_id}"
            response = self.session.get(status_url)
            response.raise_for_status()
            
            task_data = response.json()
            status = task_data.get("status")
            
            if status != "SUCCEEDED":
                print(f"[MeshyIngest] Job {job_id} status: {status}")
                return None
            
            # Get model URL (GLB format)
            model_url = task_data.get("model_url")
            if not model_url:
                print(f"[MeshyIngest] No model URL in response")
                return None
            
            # Download mesh
            mesh_response = self.session.get(model_url)
            mesh_response.raise_for_status()
            
            return mesh_response.content
        
        except Exception as e:
            print(f"[MeshyIngest] Error fetching mesh: {e}")
            return None
    
    def get_file_format(self, job_id: str) -> FileFormat:
        """Meshy.ai returns GLB format."""
        return FileFormat.GLB
    
    def create_text_to_3d_task(self, prompt: str, art_style: str = "realistic",
                               negative_prompt: str = "") -> Optional[str]:
        """
        Create a new text-to-3D generation task.
        
        Returns:
            Job ID if successful, None otherwise
        """
        try:
            url = f"{self.BASE_URL}/text-to-3d"
            payload = {
                "mode": "preview",  # or "refine" for higher quality
                "prompt": prompt,
                "art_style": art_style,
                "negative_prompt": negative_prompt
            }
            
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            
            task_data = response.json()
            return task_data.get("result")
        
        except Exception as e:
            print(f"[MeshyIngest] Error creating task: {e}")
            return None
    
    def wait_for_completion(self, job_id: str, timeout: int = 300, 
                           poll_interval: int = 10) -> bool:
        """
        Wait for task to complete.
        
        Returns:
            True if completed successfully, False otherwise
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                status_url = f"{self.BASE_URL}/text-to-3d/{job_id}"
                response = self.session.get(status_url)
                response.raise_for_status()
                
                task_data = response.json()
                status = task_data.get("status")
                
                if status == "SUCCEEDED":
                    return True
                elif status in ["FAILED", "EXPIRED"]:
                    print(f"[MeshyIngest] Task failed: {status}")
                    return False
                
                # Still processing
                progress = task_data.get("progress", 0)
                print(f"[MeshyIngest] Progress: {progress}%")
                
                time.sleep(poll_interval)
            
            except Exception as e:
                print(f"[MeshyIngest] Error checking status: {e}")
                return False
        
        print(f"[MeshyIngest] Timeout after {timeout}s")
        return False


# ═══════════════════════════════════════════════════════════════════════════
# TRIPO3D INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════

class TripoIngestHook(APIIngestHook):
    """
    Integration hook for Tripo3D API.
    
    Tripo3D provides fast image-to-3D generation.
    API Docs: https://platform.tripo3d.ai/docs
    
    Usage:
        hook = TripoIngestHook(api_key="your_api_key")
        report = hook.ingest(task_id="tripo_task_123")
    """
    
    BASE_URL = "https://api.tripo3d.ai/v1"
    
    def fetch_mesh(self, job_id: str) -> Optional[bytes]:
        """
        Fetch mesh from Tripo3D.
        
        Workflow:
        1. Check task status
        2. Get model file (GLB or FBX)
        3. Download mesh
        """
        try:
            # Get task details
            task_url = f"{self.BASE_URL}/task/{job_id}"
            response = self.session.get(task_url)
            response.raise_for_status()
            
            task_data = response.json()
            status = task_data.get("data", {}).get("status")
            
            if status != "success":
                print(f"[TripoIngest] Task {job_id} status: {status}")
                return None
            
            # Get model download URL
            model_data = task_data.get("data", {}).get("output", {})
            model_url = model_data.get("model")  # GLB format
            
            if not model_url:
                print(f"[TripoIngest] No model URL in response")
                return None
            
            # Download mesh
            mesh_response = self.session.get(model_url)
            mesh_response.raise_for_status()
            
            return mesh_response.content
        
        except Exception as e:
            print(f"[TripoIngest] Error fetching mesh: {e}")
            return None
    
    def get_file_format(self, job_id: str) -> FileFormat:
        """Tripo3D returns GLB format by default."""
        return FileFormat.GLB
    
    def create_image_to_3d_task(self, image_path: str, model_version: str = "default") -> Optional[str]:
        """
        Create a new image-to-3D generation task.
        
        Returns:
            Task ID if successful, None otherwise
        """
        try:
            url = f"{self.BASE_URL}/task"
            
            # Upload image
            with open(image_path, 'rb') as f:
                files = {'file': f}
                payload = {
                    "type": "image_to_model",
                    "model_version": model_version
                }
                
                response = self.session.post(url, data=payload, files=files)
                response.raise_for_status()
                
                task_data = response.json()
                return task_data.get("data", {}).get("task_id")
        
        except Exception as e:
            print(f"[TripoIngest] Error creating task: {e}")
            return None


# ═══════════════════════════════════════════════════════════════════════════
# KAEDIM INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════

class KaedimIngestHook(APIIngestHook):
    """
    Integration hook for Kaedim API.
    
    Kaedim provides professional concept art to 3D conversion.
    API Docs: https://api.kaedim3d.com/docs
    
    Usage:
        hook = KaedimIngestHook(api_key="your_api_key")
        report = hook.ingest(asset_id="kaedim_asset_123")
    """
    
    BASE_URL = "https://api.kaedim3d.com/api/v1"
    
    def fetch_mesh(self, job_id: str) -> Optional[bytes]:
        """Fetch mesh from Kaedim."""
        try:
            # Get asset details
            asset_url = f"{self.BASE_URL}/assets/{job_id}"
            response = self.session.get(asset_url)
            response.raise_for_status()
            
            asset_data = response.json()
            status = asset_data.get("status")
            
            if status != "completed":
                print(f"[KaedimIngest] Asset {job_id} status: {status}")
                return None
            
            # Get download URL (FBX format)
            download_url = asset_data.get("fbx_url")
            if not download_url:
                print(f"[KaedimIngest] No download URL in response")
                return None
            
            # Download mesh
            mesh_response = self.session.get(download_url)
            mesh_response.raise_for_status()
            
            return mesh_response.content
        
        except Exception as e:
            print(f"[KaedimIngest] Error fetching mesh: {e}")
            return None
    
    def get_file_format(self, job_id: str) -> FileFormat:
        """Kaedim returns FBX format."""
        return FileFormat.FBX


# ═══════════════════════════════════════════════════════════════════════════
# GENERIC REST API HOOK
# ═══════════════════════════════════════════════════════════════════════════

class GenericAPIIngestHook(APIIngestHook):
    """
    Generic REST API hook for custom endpoints.
    
    Use this for integrating with custom 3D generation services.
    
    Usage:
        hook = GenericAPIIngestHook(
            api_key="your_api_key",
            base_url="https://your-api.com/v1",
            download_endpoint="/models/{job_id}/download"
        )
        report = hook.ingest(job_id="custom_job_123")
    """
    
    def __init__(self, api_key: str, base_url: str, download_endpoint: str,
                 file_format: FileFormat = FileFormat.GLB):
        super().__init__(api_key)
        self.base_url = base_url.rstrip('/')
        self.download_endpoint = download_endpoint
        self.default_format = file_format
    
    def fetch_mesh(self, job_id: str) -> Optional[bytes]:
        """Fetch mesh from generic endpoint."""
        try:
            # Build download URL
            url = self.base_url + self.download_endpoint.format(job_id=job_id)
            
            # Download mesh
            response = self.session.get(url)
            response.raise_for_status()
            
            return response.content
        
        except Exception as e:
            print(f"[GenericAPIIngest] Error fetching mesh: {e}")
            return None
    
    def get_file_format(self, job_id: str) -> FileFormat:
        """Return configured file format."""
        return self.default_format


# ═══════════════════════════════════════════════════════════════════════════
# BATCH API INGESTION
# ═══════════════════════════════════════════════════════════════════════════

class BatchAPIIngestion:
    """
    Batch ingest multiple assets from API services.
    
    Supports parallel fetching and ingestion.
    """
    
    @staticmethod
    def ingest_multiple(hook: APIIngestHook, job_ids: List[str],
                       target_pipeline: TargetPipeline = TargetPipeline.GENERIC,
                       **ingest_kwargs) -> List[IngestReport]:
        """
        Ingest multiple assets from an API.
        
        Returns:
            List of ingest reports (one per job)
        """
        reports = []
        
        for job_id in job_ids:
            print(f"[BatchIngest] Processing {job_id}...")
            report = hook.ingest(job_id, target_pipeline, **ingest_kwargs)
            reports.append(report)
            
            # Brief pause to avoid rate limiting
            time.sleep(0.5)
        
        return reports
    
    @staticmethod
    def get_summary(reports: List[IngestReport]) -> Dict[str, Any]:
        """Generate summary statistics for batch ingestion."""
        total = len(reports)
        trusted = sum(1 for r in reports if r.trust_classification.value == "trusted")
        conditional = sum(1 for r in reports if r.trust_classification.value == "conditionally_trusted")
        rejected = sum(1 for r in reports if r.trust_classification.value == "rejected")
        
        avg_risk = sum(r.risk_score for r in reports) / total if total > 0 else 0
        avg_time = sum(r.ingest_time_seconds for r in reports) / total if total > 0 else 0
        
        return {
            "total_assets": total,
            "trusted": trusted,
            "conditionally_trusted": conditional,
            "rejected": rejected,
            "success_rate": (trusted + conditional) / total if total > 0 else 0,
            "avg_risk_score": avg_risk,
            "avg_ingest_time": avg_time
        }


# ═══════════════════════════════════════════════════════════════════════════
# CONVENIENCE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def ingest_from_meshy(api_key: str, job_id: str, 
                      target_pipeline: TargetPipeline = TargetPipeline.GAME) -> IngestReport:
    """Quick function: Ingest from Meshy.ai."""
    hook = MeshyIngestHook(api_key)
    return hook.ingest(job_id, target_pipeline)


def ingest_from_tripo(api_key: str, task_id: str,
                     target_pipeline: TargetPipeline = TargetPipeline.GAME) -> IngestReport:
    """Quick function: Ingest from Tripo3D."""
    hook = TripoIngestHook(api_key)
    return hook.ingest(task_id, target_pipeline)


def ingest_from_kaedim(api_key: str, asset_id: str,
                      target_pipeline: TargetPipeline = TargetPipeline.GAME) -> IngestReport:
    """Quick function: Ingest from Kaedim."""
    hook = KaedimIngestHook(api_key)
    return hook.ingest(asset_id, target_pipeline)


# ═══════════════════════════════════════════════════════════════════════════
# PIXELSYNTH INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════

def ingest_api_for_pixelsynth(hook: APIIngestHook, job_id: str) -> IngestReport:
    """
    Ingest API-generated mesh for PixelSynth rendering.
    
    Uses strictest sanitization profile optimized for pixel-perfect sprites.
    """
    from .external_mesh_ingest_schemas import StrictnessLevel, NgonPolicy, MaterialPolicy
    
    return hook.ingest(
        job_id=job_id,
        target_pipeline=TargetPipeline.PIXEL,
        strictness=StrictnessLevel.CRITICAL,
        poly_budget=10000,
        ngon_policy=NgonPolicy.TRIANGULATE,
        material_policy=MaterialPolicy.STRIP_FORCE,
        pixel_perfect_mode=True,
        reject_on=["non_manifold", "degenerate_faces", "extreme_scale"]
    )
