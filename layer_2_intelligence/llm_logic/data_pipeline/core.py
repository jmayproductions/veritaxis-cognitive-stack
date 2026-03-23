"""
Core Data Pipeline Module - Orchestrates ETL operations.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set, Callable
from datetime import datetime
import logging

# Try to import BaseModule from relative path, fallback to absolute imports
try:
    from ...base_module import BaseModule
except (ImportError, ValueError):
    import sys
    from pathlib import Path
    codebase_root = Path(__file__).parent.parent.parent.parent
    if str(codebase_root) not in sys.path:
        sys.path.insert(0, str(codebase_root))
    try:
        from codebase.base_module import BaseModule
    except ImportError:
        # Create a fallback BaseModule if it doesn't exist
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0"):
                self.name = name
                self.version = version


class PipelineStage(Enum):
    """Pipeline processing stages."""
    INGESTION = "ingestion"
    VALIDATION = "validation"
    TRANSFORMATION = "transformation"
    ENRICHMENT = "enrichment"
    OUTPUT = "output"


class PipelineStatus(Enum):
    """Pipeline execution status."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL_SUCCESS = "partial_success"


class DataFormat(Enum):
    """Supported data formats."""
    JSON = "json"
    CSV = "csv"
    PARQUET = "parquet"
    AVRO = "avro"
    TEXT = "text"
    BINARY = "binary"


class ValidationLevel(Enum):
    """Data validation levels."""
    NONE = "none"
    BASIC = "basic"
    STANDARD = "standard"
    STRICT = "strict"


@dataclass
class PipelineConfig:
    """Pipeline configuration."""
    pipeline_id: str
    stages: List[PipelineStage]
    validation_level: ValidationLevel
    enable_caching: bool
    retry_on_failure: bool
    max_retries: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'pipeline_id': self.pipeline_id,
            'stages': [s.value for s in self.stages],
            'validation_level': self.validation_level.value,
            'enable_caching': self.enable_caching,
            'max_retries': self.max_retries
        }


@dataclass
class PipelineRun:
    """Pipeline execution run."""
    run_id: str
    pipeline_id: str
    start_time: datetime
    end_time: Optional[datetime]
    status: PipelineStatus
    stages_completed: List[PipelineStage]
    records_processed: int
    records_failed: int
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'run_id': self.run_id,
            'pipeline_id': self.pipeline_id,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'status': self.status.value,
            'stages_completed': [s.value for s in self.stages_completed],
            'records_processed': self.records_processed,
            'records_failed': self.records_failed
        }


class DataPipelineModule(BaseModule):
    """
    Comprehensive data pipeline orchestrator.
    
    Integrates:
    - Data ingestion from multiple sources
    - Data transformation and cleaning
    - Schema validation
    - Pipeline orchestration
    - Error handling and retry logic
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.module_name = "DataPipeline"
        
        # Pipeline configuration
        self.validation_level = ValidationLevel(
            self.config.get('validation_level', 'standard')
        )
        self.enable_caching = self.config.get('enable_caching', True)
        self.retry_on_failure = self.config.get('retry_on_failure', True)
        self.max_retries = self.config.get('max_retries', 3)
        
        # Pipeline registry
        self.pipelines: Dict[str, PipelineConfig] = {}
        self.pipeline_runs: List[PipelineRun] = []
        
        # Cache
        self.cache: Dict[str, Any] = {}
        
        # Statistics
        self.stats = {
            'total_pipelines': 0,
            'total_runs': 0,
            'successful_runs': 0,
            'failed_runs': 0,
            'total_records_processed': 0,
            'total_records_failed': 0,
            'by_stage': {s: 0 for s in PipelineStage},
            'by_status': {s: 0 for s in PipelineStatus}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute pipeline operation.
        
        Args:
            inputs: Dictionary containing:
                - operation: 'create', 'run', 'query'
                - data: Operation-specific data
                
        Returns:
            Dictionary with operation result
        """
        operation = inputs.get('operation', 'run')
        data = inputs.get('data', {})
        
        if operation == 'create':
            return self._handle_create_pipeline(data)
        elif operation == 'run':
            return self._handle_run_pipeline(data)
        elif operation == 'query':
            return self._handle_query_runs(data)
        else:
            return {'error': f'Unknown operation: {operation}'}
    
    def create_pipeline(
        self,
        pipeline_id: str,
        stages: List[PipelineStage],
        validation_level: Optional[ValidationLevel] = None
    ) -> PipelineConfig:
        """Create a new pipeline."""
        validation_level = validation_level or self.validation_level
        
        pipeline = PipelineConfig(
            pipeline_id=pipeline_id,
            stages=stages,
            validation_level=validation_level,
            enable_caching=self.enable_caching,
            retry_on_failure=self.retry_on_failure,
            max_retries=self.max_retries
        )
        
        self.pipelines[pipeline_id] = pipeline
        
        self.stats['total_pipelines'] += 1
        
        self.logger.info(
            f"Created pipeline: {pipeline_id} with {len(stages)} stages"
        )
        
        return pipeline
    
    def run_pipeline(
        self,
        pipeline_id: str,
        input_data: List[Dict[str, Any]]
    ) -> PipelineRun:
        """Execute a pipeline."""
        if pipeline_id not in self.pipelines:
            raise ValueError(f"Pipeline {pipeline_id} not found")
        
        pipeline = self.pipelines[pipeline_id]
        run_id = f"run_{self.stats['total_runs'] + 1}"
        
        run = PipelineRun(
            run_id=run_id,
            pipeline_id=pipeline_id,
            start_time=datetime.now(),
            end_time=None,
            status=PipelineStatus.RUNNING,
            stages_completed=[],
            records_processed=0,
            records_failed=0,
            error_message=None
        )
        
        self.stats['total_runs'] += 1
        
        try:
            # Execute stages
            data = input_data
            
            for stage in pipeline.stages:
                self.logger.info(f"Executing stage: {stage.value}")
                
                data, stage_result = self._execute_stage(stage, data, pipeline)
                
                run.stages_completed.append(stage)
                self.stats['by_stage'][stage] += 1
                
                if stage_result['failed'] > 0 and pipeline.validation_level == ValidationLevel.STRICT:
                    raise Exception(f"Stage {stage.value} had {stage_result['failed']} failures")
            
            # Success
            run.status = PipelineStatus.SUCCESS
            run.records_processed = len(data)
            self.stats['successful_runs'] += 1
            self.stats['total_records_processed'] += len(data)
            
        except Exception as e:
            # Failure
            run.status = PipelineStatus.FAILED
            run.error_message = str(e)
            self.stats['failed_runs'] += 1
            
            self.logger.error(f"Pipeline {pipeline_id} failed: {e}")
        
        finally:
            run.end_time = datetime.now()
            self.pipeline_runs.append(run)
            self.stats['by_status'][run.status] += 1
        
        return run
    
    def _execute_stage(
        self,
        stage: PipelineStage,
        data: List[Dict[str, Any]],
        pipeline: PipelineConfig
    ) -> tuple[List[Dict[str, Any]], Dict[str, int]]:
        """Execute a pipeline stage."""
        processed = []
        failed = 0
        
        for record in data:
            try:
                if stage == PipelineStage.INGESTION:
                    processed_record = self._ingest_record(record)
                
                elif stage == PipelineStage.VALIDATION:
                    if self._validate_record(record, pipeline.validation_level):
                        processed_record = record
                    else:
                        failed += 1
                        continue
                
                elif stage == PipelineStage.TRANSFORMATION:
                    processed_record = self._transform_record(record)
                
                elif stage == PipelineStage.ENRICHMENT:
                    processed_record = self._enrich_record(record)
                
                else:  # OUTPUT
                    processed_record = record
                
                processed.append(processed_record)
                
            except Exception as e:
                failed += 1
                self.logger.warning(f"Record processing failed in {stage.value}: {e}")
        
        return processed, {'processed': len(processed), 'failed': failed}
    
    def _ingest_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Ingest a data record."""
        # Add metadata
        return {
            **record,
            '_ingested_at': datetime.now().isoformat(),
            '_pipeline_module': 'data_pipeline'
        }
    
    def _validate_record(self, record: Dict[str, Any], level: ValidationLevel) -> bool:
        """Validate a record."""
        if level == ValidationLevel.NONE:
            return True
        
        # Basic validation
        if level in [ValidationLevel.BASIC, ValidationLevel.STANDARD, ValidationLevel.STRICT]:
            if not isinstance(record, dict):
                return False
            if not record:
                return False
        
        # Standard validation
        if level in [ValidationLevel.STANDARD, ValidationLevel.STRICT]:
            # Check for required fields (example)
            if 'id' not in record and 'text' not in record:
                return False
        
        # Strict validation
        if level == ValidationLevel.STRICT:
            # Type checking
            for key, value in record.items():
                if value is None:
                    return False
        
        return True
    
    def _transform_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Transform a record."""
        # Example transformations
        transformed = record.copy()
        
        # Normalize text fields
        if 'text' in transformed and isinstance(transformed['text'], str):
            transformed['text'] = transformed['text'].strip()
            transformed['text_length'] = len(transformed['text'])
        
        # Add computed fields
        transformed['_transformed_at'] = datetime.now().isoformat()
        
        return transformed
    
    def _enrich_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich a record with additional data."""
        enriched = record.copy()
        
        # Add enrichment metadata
        enriched['_enriched_at'] = datetime.now().isoformat()
        
        # Example: Add computed features
        if 'text' in enriched:
            text = enriched['text']
            enriched['word_count'] = len(text.split()) if isinstance(text, str) else 0
        
        return enriched
    
    def get_pipeline_status(self, pipeline_id: str) -> Optional[Dict[str, Any]]:
        """Get pipeline status."""
        if pipeline_id not in self.pipelines:
            return None
        
        # Get recent runs
        recent_runs = [
            r for r in self.pipeline_runs[-10:]
            if r.pipeline_id == pipeline_id
        ]
        
        successful = sum(1 for r in recent_runs if r.status == PipelineStatus.SUCCESS)
        success_rate = successful / len(recent_runs) if recent_runs else 0
        
        return {
            'pipeline_id': pipeline_id,
            'total_runs': len([r for r in self.pipeline_runs if r.pipeline_id == pipeline_id]),
            'recent_runs': len(recent_runs),
            'success_rate': success_rate,
            'last_run': recent_runs[-1].to_dict() if recent_runs else None
        }
    
    def _handle_create_pipeline(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle create pipeline operation."""
        pipeline_id = data.get('pipeline_id', f'pipeline_{self.stats["total_pipelines"] + 1}')
        stages = [PipelineStage(s) for s in data.get('stages', ['ingestion', 'validation', 'transformation'])]
        
        pipeline = self.create_pipeline(pipeline_id, stages)
        
        return {
            'success': True,
            'pipeline': pipeline.to_dict()
        }
    
    def _handle_run_pipeline(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle run pipeline operation."""
        pipeline_id = data.get('pipeline_id')
        input_data = data.get('input_data', [])
        
        run = self.run_pipeline(pipeline_id, input_data)
        
        return {
            'success': run.status == PipelineStatus.SUCCESS,
            'run': run.to_dict()
        }
    
    def _handle_query_runs(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle query runs operation."""
        pipeline_id = data.get('pipeline_id')
        limit = data.get('limit', 10)
        
        if pipeline_id:
            runs = [r for r in self.pipeline_runs if r.pipeline_id == pipeline_id]
        else:
            runs = self.pipeline_runs
        
        return {
            'success': True,
            'count': len(runs),
            'runs': [r.to_dict() for r in runs[-limit:]]
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pipeline statistics."""
        success_rate = (
            self.stats['successful_runs'] / max(self.stats['total_runs'], 1)
        )
        
        return {
            'total_pipelines': self.stats['total_pipelines'],
            'total_runs': self.stats['total_runs'],
            'successful_runs': self.stats['successful_runs'],
            'failed_runs': self.stats['failed_runs'],
            'success_rate': success_rate,
            'total_records_processed': self.stats['total_records_processed'],
            'total_records_failed': self.stats['total_records_failed'],
            'stage_execution_counts': self.stats['by_stage'],
            'status_distribution': self.stats['by_status']
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema."""
        return {
            'type': 'object',
            'properties': {
                'success': {'type': 'boolean'},
                'data': {
                    'type': 'object',
                    'description': 'Pipeline execution results'
                }
            }
        }
    
    # Cross-Module Integrations
    
    def integrate_with_data_quality(self, quality_module):
        """Monitor data quality through pipeline."""
        self.logger.info("Integration: DataQuality monitoring pipeline data")
        return {
            'validate_input_quality': True,
            'track_quality_metrics': True,
            'validation_level': self.validation_level.value,
            'detect_drift': True
        }
    
    def integrate_with_observability(self, observability_module):
        """Enable observability for pipelines."""
        self.logger.info("Integration: Observability tracking pipeline execution")
        return {
            'trace_pipeline_runs': True,
            'log_stage_execution': True,
            'track_processing_time': True,
            'emit_pipeline_events': True,
            'metrics_to_track': [
                'records_processed',
                'records_failed',
                'stage_duration',
                'pipeline_success_rate'
            ]
        }
    
    def integrate_with_rag_indexing(self, indexing_module):
        """Feed processed data to RAG indexing."""
        self.logger.info("Integration: RAGIndexing consuming pipeline output")
        return {
            'auto_index_output': True,
            'batch_indexing': True,
            'index_after_stage': PipelineStage.TRANSFORMATION.value,
            'validate_before_indexing': True
        }
    
    def integrate_with_batch_finetune(self, finetune_module):
        """Prepare data for batch fine-tuning."""
        self.logger.info("Integration: BatchFineTune using pipeline data")
        return {
            'prepare_training_data': True,
            'split_train_val_test': True,
            'format_for_finetuning': True,
            'validation_level': ValidationLevel.STRICT.value
        }
    
    def integrate_with_production_monitor(self, monitor_module):
        """Monitor pipeline health in production."""
        self.logger.info("Integration: ProductionMonitor tracking pipeline health")
        return {
            'monitor_pipeline_runs': True,
            'alert_on_failures': True,
            'track_success_rate': True,
            'monitor_processing_latency': True,
            'statistics': self.get_statistics()
        }
