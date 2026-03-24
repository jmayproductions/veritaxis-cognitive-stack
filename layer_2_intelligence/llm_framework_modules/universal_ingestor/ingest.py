#!/usr/bin/env python3
"""
Universal Ingestor - Main CLI Interface

Production-ready ingestion pipeline with progress tracking, checkpointing, and parallel processing.
"""

import argparse
import logging
import os
import sys
import time
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import signal

from rich.console import Console
from rich.logging import RichHandler
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
from rich.panel import Panel
import psutil

# Local imports
from ingestor.config import load_config, apply_profile, save_config
from ingestor.discovery import discover_files, save_file_catalog, FileMetadata
from loaders import LoaderManager
from preprocessing import PreprocessingPipeline

logger = logging.getLogger(__name__)
console = Console()


class UniversalIngestor:
    """Main ingestion orchestrator with checkpointing and progress tracking."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the ingestor with configuration."""
        self.config = load_config(config_path)
        self.start_time = None
        self.checkpoint_data = {}
        self.processed_files = 0
        self.total_files = 0
        self.should_stop = False
        
        # Initialize components
        self.loader_manager = LoaderManager(self.config.dict().get('loaders', {}))
        self.preprocessing_pipeline = PreprocessingPipeline(self.config)
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        # Setup directories
        self._setup_output_directories()
        
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        console.print("\\n🛑 Shutdown signal received, finishing current operations...", style="yellow")
        self.should_stop = True
    
    def _setup_output_directories(self):
        """Create output directories."""
        base_path = Path(self.config.output.base_path)
        
        directories = [
            base_path / self.config.output.vectors,
            base_path / self.config.output.metadata,
            base_path / self.config.output.extracted_text,
            base_path / self.config.output.extracted_images,
            base_path / self.config.output.logs,
            base_path / self.config.output.checkpoints,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            
        logger.info(f"Output directories created in {base_path}")
    
    def _setup_logging(self):
        """Setup rich logging with file and console output."""
        # Clear existing handlers
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
        
        # Setup rich console handler
        console_handler = RichHandler(
            console=console,
            rich_tracebacks=True,
            markup=True
        )
        console_handler.setLevel(getattr(logging, self.config.logging.level))
        
        # Setup file handler
        log_dir = Path(self.config.output.base_path) / self.config.output.logs
        log_file = log_dir / f"ingestion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(self.config.logging.format))
        
        # Configure root logger
        logging.basicConfig(
            level=logging.DEBUG,
            handlers=[console_handler, file_handler],
            format=self.config.logging.format
        )
        
        logger.info(f"Logging setup complete. Log file: {log_file}")
    
    def _load_checkpoint(self) -> Dict:
        """Load checkpoint data if available."""
        checkpoint_dir = Path(self.config.output.base_path) / self.config.output.checkpoints
        checkpoint_file = checkpoint_dir / "ingestion_checkpoint.json"
        
        if checkpoint_file.exists() and self.config.processing.resume_on_restart:
            try:
                with open(checkpoint_file, 'r') as f:
                    checkpoint_data = json.load(f)
                
                logger.info(f"Loaded checkpoint with {checkpoint_data.get('processed_count', 0)} files processed")
                return checkpoint_data
                
            except Exception as e:
                logger.warning(f"Failed to load checkpoint: {e}")
        
        return {}
    
    def _save_checkpoint(self, processed_files: List[str], failed_files: List[Dict]):
        """Save checkpoint data."""
        checkpoint_dir = Path(self.config.output.base_path) / self.config.output.checkpoints
        checkpoint_file = checkpoint_dir / "ingestion_checkpoint.json"
        
        checkpoint_data = {
            'timestamp': datetime.now().isoformat(),
            'processed_count': len(processed_files),
            'failed_count': len(failed_files),
            'processed_files': processed_files,
            'failed_files': failed_files,
            'config_hash': hash(str(self.config.dict())),
            'total_files': self.total_files
        }
        
        try:
            with open(checkpoint_file, 'w') as f:
                json.dump(checkpoint_data, f, indent=2)
            
            logger.debug(f"Checkpoint saved: {len(processed_files)} files processed")
            
        except Exception as e:
            logger.error(f"Failed to save checkpoint: {e}")
    
    def _get_system_stats(self) -> Dict:
        """Get current system resource usage."""
        process = psutil.Process()
        
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'memory_used_gb': process.memory_info().rss / (1024**3),
            'disk_usage_percent': psutil.disk_usage(self.config.output.base_path).percent,
            'files_processed': self.processed_files,
            'processing_rate': self.processed_files / max((time.time() - self.start_time), 1) if self.start_time else 0
        }
    
    def _check_system_resources(self) -> bool:
        """Check if system resources are within limits."""
        stats = self._get_system_stats()
        
        # Check memory usage
        if stats['memory_percent'] > self.config.monitoring.memory_threshold * 100:
            logger.warning(f"High memory usage: {stats['memory_percent']:.1f}%")
            return False
        
        # Check disk space
        if stats['disk_usage_percent'] > (1 - self.config.monitoring.disk_space_threshold) * 100:
            logger.warning(f"Low disk space: {stats['disk_usage_percent']:.1f}% used")
            return False
        
        return True
    
    def discover_phase(self, input_path: Optional[str] = None) -> List[FileMetadata]:
        """Run file discovery phase."""
        console.print(Panel.fit("🔍 File Discovery Phase", style="blue bold"))
        
        input_path = input_path or self.config.input.base_path
        
        # Run discovery
        file_metadata = discover_files(
            self.config,
            input_path,
            parallel=self.config.processing.max_workers > 1
        )
        
        self.total_files = len(file_metadata)
        
        # Save file catalog
        catalog_path = Path(self.config.output.base_path) / self.config.output.metadata / "file_catalog.json"
        save_file_catalog(file_metadata, catalog_path, "json")
        
        # Display discovery results
        table = Table(title="Discovery Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta")
        
        total_size_gb = sum(f.size for f in file_metadata) / (1024**3)
        duplicates = sum(1 for f in file_metadata if f.is_duplicate)
        
        table.add_row("Total Files Found", f"{len(file_metadata):,}")
        table.add_row("Total Size", f"{total_size_gb:.2f} GB")
        table.add_row("Duplicates Found", f"{duplicates:,}")
        table.add_row("Unique Files", f"{len(file_metadata) - duplicates:,}")
        
        # File type breakdown
        type_counts = {}
        for f in file_metadata:
            ext = f.extension or "no_extension"
            type_counts[ext] = type_counts.get(ext, 0) + 1
        
        table.add_row("File Types", f"{len(type_counts)} different types")
        
        console.print(table)
        
        return file_metadata
    
    def processing_phase(self, file_metadata: List[FileMetadata]) -> Dict:
        """Run main processing phase."""
        console.print(Panel.fit("⚙️ Processing Phase", style="green bold"))
        
        # Load checkpoint
        checkpoint = self._load_checkpoint()
        processed_files = set(checkpoint.get('processed_files', []))
        failed_files = checkpoint.get('failed_files', [])
        
        # Filter files to process
        files_to_process = [
            f for f in file_metadata 
            if f.path not in processed_files and not f.is_duplicate
        ]
        
        if not files_to_process:
            console.print("✅ All files already processed!", style="green")
            return {'processed': len(processed_files), 'failed': len(failed_files)}
        
        console.print(f"📊 Processing {len(files_to_process):,} files...")
        
        # Process files with progress tracking
        with Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TextColumn("•"),
            TextColumn("{task.completed:,}/{task.total:,} files"),
            TimeElapsedColumn(),
            console=console,
            refresh_per_second=2
        ) as progress:
            
            task = progress.add_task("Processing files...", total=len(files_to_process))
            
            for i, file_meta in enumerate(files_to_process):
                if self.should_stop:
                    console.print("\\n🛑 Processing stopped by user", style="yellow")
                    break
                
                try:
                    # Check system resources periodically
                    if i % 100 == 0 and not self._check_system_resources():
                        console.print("⚠️ System resource limits reached, pausing...", style="yellow")
                        time.sleep(5)
                    
                    # Load file content
                    file_path = Path(file_meta.path)
                    loaded_content = self.loader_manager.load_file(file_path)
                    
                    if not loaded_content.success:
                        failed_files.append({
                            'path': file_meta.path,
                            'error': loaded_content.error_message,
                            'timestamp': datetime.now().isoformat()
                        })
                        continue
                    
                    # Preprocess if applicable
                    if file_meta.extension in {'.png', '.jpg', '.jpeg', '.gif', '.mp4', '.avi'}:
                        preprocess_result = self.preprocessing_pipeline.process_file(file_path)
                        if not preprocess_result.success:
                            logger.warning(f"Preprocessing failed for {file_path}: {preprocess_result.error_message}")
                    
                    # TODO: Add OCR, AI enrichment, vectorization, and storage steps here
                    
                    processed_files.add(file_meta.path)
                    self.processed_files += 1
                    
                    # Save checkpoint periodically
                    if len(processed_files) % self.config.processing.checkpoint_interval == 0:
                        self._save_checkpoint(list(processed_files), failed_files)
                    
                    progress.update(task, advance=1)
                    
                except Exception as e:
                    logger.error(f"Error processing {file_meta.path}: {e}")
                    failed_files.append({
                        'path': file_meta.path,
                        'error': str(e),
                        'timestamp': datetime.now().isoformat()
                    })
                    continue
        
        # Final checkpoint save
        self._save_checkpoint(list(processed_files), failed_files)
        
        # Return processing statistics
        return {
            'processed': len(processed_files),
            'failed': len(failed_files),
            'skipped_duplicates': sum(1 for f in file_metadata if f.is_duplicate)
        }
    
    def run_full_pipeline(self, input_path: Optional[str] = None) -> Dict:
        """Run the complete ingestion pipeline."""
        self.start_time = time.time()
        
        console.print(Panel.fit(
            f"🚀 Universal Ingestor v0.1.0\\n"
            f"Mode: {self.config.processing.mode}\\n"
            f"Input: {input_path or self.config.input.base_path}\\n"
            f"Output: {self.config.output.base_path}",
            title="Starting Ingestion Pipeline",
            style="bold blue"
        ))
        
        try:
            # Phase 1: Discovery
            file_metadata = self.discover_phase(input_path)
            
            if not file_metadata:
                console.print("❌ No files found to process", style="red")
                return {'status': 'no_files'}
            
            # Phase 2: Processing
            processing_stats = self.processing_phase(file_metadata)
            
            # Calculate final statistics
            total_time = time.time() - self.start_time
            
            # Display final results
            result_table = Table(title="Final Results")
            result_table.add_column("Metric", style="cyan")
            result_table.add_column("Value", style="magenta")
            
            result_table.add_row("Total Processing Time", f"{total_time:.2f} seconds")
            result_table.add_row("Files Processed", f"{processing_stats['processed']:,}")
            result_table.add_row("Files Failed", f"{processing_stats['failed']:,}")
            result_table.add_row("Duplicates Skipped", f"{processing_stats['skipped_duplicates']:,}")
            result_table.add_row("Processing Rate", f"{processing_stats['processed']/total_time:.2f} files/sec")
            
            console.print(result_table)
            
            if processing_stats['failed'] == 0:
                console.print("✅ Ingestion completed successfully!", style="bold green")
            else:
                console.print(f"⚠️ Ingestion completed with {processing_stats['failed']} failures", style="yellow")
            
            return {
                'status': 'completed',
                'total_time': total_time,
                **processing_stats
            }
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            console.print(f"❌ Pipeline failed: {e}", style="bold red")
            return {'status': 'failed', 'error': str(e)}


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Universal Ingestor - Production-ready document, image, and video ingestion pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ingest.py --input ./documents --mode fast
  python ingest.py --config custom_config.yaml --resume
  python ingest.py --input ./data --mode full --workers 8
  python ingest.py --discover-only --input ./large_dataset
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        type=str,
        help='Input directory to process (overrides config)'
    )
    
    parser.add_argument(
        '--config', '-c',
        type=str,
        default='config.yaml',
        help='Configuration file path (default: config.yaml)'
    )
    
    parser.add_argument(
        '--mode', '-m',
        choices=['fast', 'balanced', 'full', 'custom'],
        help='Processing mode (overrides config)'
    )
    
    parser.add_argument(
        '--workers', '-w',
        type=int,
        help='Number of worker processes (overrides config)'
    )
    
    parser.add_argument(
        '--resume', '-r',
        action='store_true',
        help='Resume from last checkpoint'
    )
    
    parser.add_argument(
        '--discover-only',
        action='store_true',
        help='Run discovery phase only (no processing)'
    )
    
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show system statistics and exit'
    )
    
    parser.add_argument(
        '--validate-config',
        action='store_true',
        help='Validate configuration and exit'
    )
    
    parser.add_argument(
        '--version', '-v',
        action='version',
        version='Universal Ingestor 0.1.0'
    )
    
    args = parser.parse_args()
    
    # Handle special commands
    if args.stats:
        stats = {
            'cpu_count': os.cpu_count(),
            'memory_total_gb': psutil.virtual_memory().total / (1024**3),
            'disk_space_gb': psutil.disk_usage('.').total / (1024**3),
            'python_version': sys.version
        }
        
        table = Table(title="System Statistics")
        table.add_column("Resource", style="cyan")
        table.add_column("Value", style="magenta")
        
        for key, value in stats.items():
            table.add_row(key.replace('_', ' ').title(), str(value))
        
        console.print(table)
        return
    
    if args.validate_config:
        try:
            config = load_config(args.config)
            console.print("✅ Configuration is valid", style="green")
            
            # Show key settings
            table = Table(title="Configuration Summary")
            table.add_column("Setting", style="cyan")
            table.add_column("Value", style="magenta")
            
            table.add_row("Processing Mode", config.processing.mode)
            table.add_row("Max Workers", str(config.processing.max_workers))
            table.add_row("Input Path", config.input.base_path)
            table.add_row("Output Path", config.output.base_path)
            table.add_row("OCR Engine", config.ocr.primary_engine)
            table.add_row("AI Enrichment", "Enabled" if config.ai_enrichment.enabled else "Disabled")
            
            console.print(table)
            return
            
        except Exception as e:
            console.print(f"❌ Configuration validation failed: {e}", style="red")
            sys.exit(1)
    
    # Load and configure the ingestor
    try:
        ingestor = UniversalIngestor(args.config)
        
        # Apply command line overrides
        if args.mode:
            ingestor.config = apply_profile(ingestor.config, args.mode)
        
        if args.workers:
            ingestor.config.processing.max_workers = args.workers
        
        if args.resume:
            ingestor.config.processing.resume_on_restart = True
        
        # Setup logging
        ingestor._setup_logging()
        
        # Run pipeline
        if args.discover_only:
            file_metadata = ingestor.discover_phase(args.input)
            console.print(f"✅ Discovery complete: {len(file_metadata):,} files found", style="green")
        else:
            result = ingestor.run_full_pipeline(args.input)
            
            if result['status'] == 'completed':
                sys.exit(0)
            else:
                sys.exit(1)
                
    except KeyboardInterrupt:
        console.print("\\n🛑 Interrupted by user", style="yellow")
        sys.exit(130)
    except Exception as e:
        console.print(f"❌ Fatal error: {e}", style="bold red")
        logger.exception("Fatal error occurred")
        sys.exit(1)


if __name__ == "__main__":
    main()