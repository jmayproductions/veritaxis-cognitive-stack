"""
Neural Pixelization System - Visualization and Monitoring
=========================================================

Comprehensive visualization and monitoring system with training progress tracking,
loss plotting, sample generation, TensorBoard integration, and real-time monitoring dashboard.

Features:
1. Real-time training progress visualization
2. Interactive loss plotting and metrics tracking
3. Sample generation and comparison during training
4. TensorBoard integration for deep monitoring
5. Web-based monitoring dashboard
6. Performance profiling and resource monitoring
7. Model architecture visualization
8. Dataset exploration and analysis

Author: AI Assistant
Date: 2024
Based on: Wu et al. "Make Your Own Sprites: Aliasing-Aware and Cell-Controllable Pixelization"
"""

import torch
import torch.nn as nn
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.animation import FuncAnimation
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.offline as pyo
from PIL import Image, ImageDraw, ImageFont
import cv2
import io
import base64
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from collections import defaultdict, deque
import threading
import queue
import warnings
from tqdm import tqdm

# TensorBoard integration
try:
    from torch.utils.tensorboard import SummaryWriter
    TENSORBOARD_AVAILABLE = True
except ImportError:
    TENSORBOARD_AVAILABLE = False
    warnings.warn("TensorBoard not available. Install with: pip install tensorboard")

# Web dashboard dependencies
try:
    import flask
    from flask import Flask, render_template, jsonify, request
    import socketio
    from flask_socketio import SocketIO, emit
    WEB_DASHBOARD_AVAILABLE = True
except ImportError:
    WEB_DASHBOARD_AVAILABLE = False
    warnings.warn("Web dashboard dependencies not available. Install with: pip install flask flask-socketio")

# System monitoring
try:
    import psutil
    import GPUtil
    SYSTEM_MONITORING_AVAILABLE = True
except ImportError:
    SYSTEM_MONITORING_AVAILABLE = False
    warnings.warn("System monitoring not available. Install with: pip install psutil gputil")

@dataclass
class VisualizationConfig:
    """Configuration for visualization and monitoring."""
    # Output settings
    output_dir: str = "visualization_output"
    save_plots: bool = True
    show_plots: bool = False
    plot_format: str = "png"  # png, pdf, svg
    plot_dpi: int = 150
    
    # TensorBoard settings
    use_tensorboard: bool = True
    tensorboard_dir: str = "tensorboard_logs"
    tensorboard_port: int = 6006
    
    # Web dashboard settings
    use_web_dashboard: bool = True
    dashboard_host: str = "localhost"
    dashboard_port: int = 5000
    dashboard_debug: bool = False
    
    # Monitoring settings
    monitor_system: bool = True
    monitor_interval: float = 1.0  # seconds
    history_length: int = 1000  # number of points to keep
    
    # Sample generation
    generate_samples: bool = True
    sample_interval: int = 100  # steps
    num_samples: int = 4
    sample_cell_sizes: List[int] = field(default_factory=lambda: [2, 4, 6, 8])
    
    # Plot styling
    style: str = "seaborn-v0_8"  # matplotlib style
    color_palette: str = "husl"  # seaborn color palette
    figure_size: Tuple[int, int] = (12, 8)

class MetricsTracker:
    """Advanced metrics tracking with visualization support."""
    
    def __init__(self, config: VisualizationConfig):
        self.config = config
        self.metrics_history = defaultdict(list)
        self.timestamps = defaultdict(list)
        self.system_metrics = defaultdict(list) if SYSTEM_MONITORING_AVAILABLE else None
        self.sample_images = []
        self.lock = threading.Lock()
        
        # Setup matplotlib style
        plt.style.use(config.style)
        sns.set_palette(config.color_palette)
        
        # Initialize output directory
        self.output_dir = Path(config.output_dir)
        self.output_dir.mkdir(exist_ok=True)
        (self.output_dir / "plots").mkdir(exist_ok=True)
        (self.output_dir / "samples").mkdir(exist_ok=True)
        
    def update_metrics(self, metrics: Dict[str, Union[float, int]], step: int, phase: str = "train"):
        """Update metrics with thread safety."""
        with self.lock:
            timestamp = datetime.now()
            
            for key, value in metrics.items():
                full_key = f"{phase}_{key}"
                self.metrics_history[full_key].append((step, value))
                self.timestamps[full_key].append(timestamp)
                
                # Keep only recent history
                if len(self.metrics_history[full_key]) > self.config.history_length:
                    self.metrics_history[full_key].pop(0)
                    self.timestamps[full_key].pop(0)
    
    def update_system_metrics(self):
        """Update system resource metrics."""
        if not SYSTEM_MONITORING_AVAILABLE:
            return
            
        with self.lock:
            timestamp = datetime.now()
            
            # CPU and memory
            cpu_percent = psutil.cpu_percent()
            memory = psutil.virtual_memory()
            
            self.system_metrics['cpu_percent'].append((timestamp, cpu_percent))
            self.system_metrics['memory_percent'].append((timestamp, memory.percent))
            self.system_metrics['memory_used_gb'].append((timestamp, memory.used / (1024**3)))
            
            # GPU metrics if available
            try:
                gpus = GPUtil.getGPUs()
                for i, gpu in enumerate(gpus):
                    self.system_metrics[f'gpu_{i}_load'].append((timestamp, gpu.load * 100))
                    self.system_metrics[f'gpu_{i}_memory'].append((timestamp, gpu.memoryPercent))
                    self.system_metrics[f'gpu_{i}_temp'].append((timestamp, gpu.temperature))
            except:
                pass
            
            # Keep only recent history
            for key in self.system_metrics:
                if len(self.system_metrics[key]) > self.config.history_length:
                    self.system_metrics[key].pop(0)
    
    def add_sample_image(self, image: np.ndarray, title: str, step: int):
        """Add sample image for visualization."""
        with self.lock:
            self.sample_images.append({
                'image': image.copy(),
                'title': title,
                'step': step,
                'timestamp': datetime.now()
            })
            
            # Keep only recent samples
            if len(self.sample_images) > 50:
                self.sample_images.pop(0)
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of current metrics."""
        with self.lock:
            summary = {}
            
            for key, history in self.metrics_history.items():
                if history:
                    values = [v for _, v in history]
                    summary[key] = {
                        'current': values[-1],
                        'mean': np.mean(values),
                        'std': np.std(values),
                        'min': np.min(values),
                        'max': np.max(values),
                        'count': len(values)
                    }
            
            return summary
    
    def plot_training_curves(self, save_path: Optional[str] = None) -> plt.Figure:
        """Generate training curves plot."""
        with self.lock:
            # Separate train and val metrics
            train_metrics = {k: v for k, v in self.metrics_history.items() if k.startswith('train_')}
            val_metrics = {k: v for k, v in self.metrics_history.items() if k.startswith('val_')}
            
            if not train_metrics and not val_metrics:
                return None
            
            # Create subplots
            n_metrics = len(set(k.split('_', 1)[1] for k in train_metrics.keys()))
            fig, axes = plt.subplots(2, max(2, n_metrics//2), figsize=self.config.figure_size)
            axes = axes.flatten() if n_metrics > 1 else [axes]
            
            plot_idx = 0
            
            # Plot each metric
            for metric_name in set(k.split('_', 1)[1] for k in train_metrics.keys()):
                if plot_idx >= len(axes):
                    break
                    
                ax = axes[plot_idx]
                
                # Train curve
                train_key = f"train_{metric_name}"
                if train_key in train_metrics:
                    steps, values = zip(*train_metrics[train_key])
                    ax.plot(steps, values, label='Train', linewidth=2)
                
                # Validation curve
                val_key = f"val_{metric_name}"
                if val_key in val_metrics:
                    steps, values = zip(*val_metrics[val_key])
                    ax.plot(steps, values, label='Validation', linewidth=2)
                
                ax.set_title(f"{metric_name.replace('_', ' ').title()}")
                ax.set_xlabel("Step")
                ax.set_ylabel("Value")
                ax.legend()
                ax.grid(True, alpha=0.3)
                
                plot_idx += 1
            
            # Hide unused subplots
            for i in range(plot_idx, len(axes)):
                axes[i].set_visible(False)
            
            plt.tight_layout()
            
            # Save if requested
            if save_path:
                plt.savefig(save_path, dpi=self.config.plot_dpi, bbox_inches='tight')
            elif self.config.save_plots:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                save_path = self.output_dir / "plots" / f"training_curves_{timestamp}.{self.config.plot_format}"
                plt.savefig(save_path, dpi=self.config.plot_dpi, bbox_inches='tight')
            
            return fig
    
    def plot_system_metrics(self, save_path: Optional[str] = None) -> Optional[plt.Figure]:
        """Generate system metrics plot."""
        if not SYSTEM_MONITORING_AVAILABLE or not self.system_metrics:
            return None
            
        with self.lock:
            fig, axes = plt.subplots(2, 2, figsize=self.config.figure_size)
            
            # CPU usage
            if 'cpu_percent' in self.system_metrics:
                times, values = zip(*self.system_metrics['cpu_percent'])
                axes[0, 0].plot(times, values, linewidth=2)
                axes[0, 0].set_title("CPU Usage (%)")
                axes[0, 0].set_ylabel("Percentage")
                axes[0, 0].grid(True, alpha=0.3)
            
            # Memory usage
            if 'memory_percent' in self.system_metrics:
                times, values = zip(*self.system_metrics['memory_percent'])
                axes[0, 1].plot(times, values, linewidth=2, color='orange')
                axes[0, 1].set_title("Memory Usage (%)")
                axes[0, 1].set_ylabel("Percentage")
                axes[0, 1].grid(True, alpha=0.3)
            
            # GPU usage (if available)
            gpu_keys = [k for k in self.system_metrics.keys() if 'gpu_' in k and '_load' in k]
            if gpu_keys:
                for i, key in enumerate(gpu_keys[:2]):  # Show first 2 GPUs
                    times, values = zip(*self.system_metrics[key])
                    axes[1, i].plot(times, values, linewidth=2, color='green')
                    axes[1, i].set_title(f"GPU {key.split('_')[1]} Load (%)")
                    axes[1, i].set_ylabel("Percentage")
                    axes[1, i].grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            # Save if requested
            if save_path:
                plt.savefig(save_path, dpi=self.config.plot_dpi, bbox_inches='tight')
            elif self.config.save_plots:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                save_path = self.output_dir / "plots" / f"system_metrics_{timestamp}.{self.config.plot_format}"
                plt.savefig(save_path, dpi=self.config.plot_dpi, bbox_inches='tight')
            
            return fig

class TensorBoardLogger:
    """TensorBoard logging integration."""
    
    def __init__(self, config: VisualizationConfig, experiment_name: str = "neural_pixelization"):
        self.config = config
        self.writer = None
        
        if TENSORBOARD_AVAILABLE and config.use_tensorboard:
            log_dir = Path(config.tensorboard_dir) / experiment_name
            log_dir.mkdir(parents=True, exist_ok=True)
            
            self.writer = SummaryWriter(log_dir)
            print(f"TensorBoard logging to: {log_dir}")
            print(f"Start TensorBoard with: tensorboard --logdir {config.tensorboard_dir} --port {config.tensorboard_port}")
        else:
            print("TensorBoard logging disabled")
    
    def log_scalar(self, tag: str, value: float, step: int):
        """Log scalar value."""
        if self.writer:
            self.writer.add_scalar(tag, value, step)
    
    def log_scalars(self, tag: str, value_dict: Dict[str, float], step: int):
        """Log multiple scalar values."""
        if self.writer:
            self.writer.add_scalars(tag, value_dict, step)
    
    def log_image(self, tag: str, image: Union[torch.Tensor, np.ndarray], step: int):
        """Log image."""
        if self.writer:
            if isinstance(image, np.ndarray):
                # Convert numpy to tensor
                if image.ndim == 3:
                    image = torch.from_numpy(image).permute(2, 0, 1)
                else:
                    image = torch.from_numpy(image)
            
            self.writer.add_image(tag, image, step)
    
    def log_images(self, tag: str, images: Union[torch.Tensor, np.ndarray], step: int):
        """Log multiple images."""
        if self.writer:
            if isinstance(images, np.ndarray):
                images = torch.from_numpy(images)
            
            self.writer.add_images(tag, images, step)
    
    def log_histogram(self, tag: str, values: Union[torch.Tensor, np.ndarray], step: int):
        """Log histogram of values."""
        if self.writer:
            if isinstance(values, np.ndarray):
                values = torch.from_numpy(values)
            
            self.writer.add_histogram(tag, values, step)
    
    def log_graph(self, model: nn.Module, input_tensor: torch.Tensor):
        """Log model graph."""
        if self.writer:
            try:
                self.writer.add_graph(model, input_tensor)
            except Exception as e:
                print(f"Warning: Could not log model graph: {e}")
    
    def close(self):
        """Close TensorBoard writer."""
        if self.writer:
            self.writer.close()

class WebDashboard:
    """Real-time web dashboard for monitoring."""
    
    def __init__(self, config: VisualizationConfig, metrics_tracker: MetricsTracker):
        self.config = config
        self.metrics_tracker = metrics_tracker
        self.app = None
        self.socketio = None
        
        if WEB_DASHBOARD_AVAILABLE and config.use_web_dashboard:
            self._setup_dashboard()
        else:
            print("Web dashboard disabled")
    
    def _setup_dashboard(self):
        """Setup Flask web dashboard."""
        self.app = Flask(__name__)
        self.app.config['SECRET_KEY'] = 'neural_pixelization_secret'
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        # Routes
        @self.app.route('/')
        def index():
            return self._render_dashboard()
        
        @self.app.route('/api/metrics')
        def get_metrics():
            return jsonify(self.metrics_tracker.get_metrics_summary())
        
        @self.app.route('/api/plots/training')
        def get_training_plot():
            fig = self.metrics_tracker.plot_training_curves()
            if fig:
                img_buffer = io.BytesIO()
                fig.plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
                img_buffer.seek(0)
                img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
                plt.close(fig)
                return jsonify({'image': f"data:image/png;base64,{img_base64}"})
            return jsonify({'image': None})
        
        # WebSocket events
        @self.socketio.on('connect')
        def handle_connect():
            print('Dashboard client connected')
            emit('status', {'message': 'Connected to Neural Pixelization Monitor'})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            print('Dashboard client disconnected')
    
    def _render_dashboard(self):
        """Render dashboard HTML."""
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Neural Pixelization Monitor</title>
            <script src="https://cdn.socket.io/4.0.0/socket.io.min.js"></script>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
                .container { max-width: 1200px; margin: 0 auto; }
                .header { text-align: center; margin-bottom: 30px; }
                .metrics-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
                .metric-card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
                .metric-value { font-size: 2em; font-weight: bold; color: #2c3e50; }
                .metric-label { color: #7f8c8d; margin-bottom: 10px; }
                .plot-container { margin: 20px 0; }
                .status { padding: 10px; background: #27ae60; color: white; border-radius: 4px; margin-bottom: 20px; }
                .error { background: #e74c3c; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Neural Pixelization Monitor</h1>
                    <div id="status" class="status">Connecting...</div>
                </div>
                
                <div id="metrics" class="metrics-grid">
                    <!-- Metrics will be populated here -->
                </div>
                
                <div class="plot-container">
                    <h2>Training Progress</h2>
                    <div id="training-plot" style="width: 100%; height: 500px;"></div>
                </div>
                
                <div class="plot-container">
                    <h2>System Metrics</h2>
                    <div id="system-plot" style="width: 100%; height: 400px;"></div>
                </div>
            </div>
            
            <script>
                const socket = io();
                
                socket.on('connect', () => {
                    document.getElementById('status').textContent = 'Connected';
                    document.getElementById('status').className = 'status';
                });
                
                socket.on('disconnect', () => {
                    document.getElementById('status').textContent = 'Disconnected';
                    document.getElementById('status').className = 'status error';
                });
                
                socket.on('status', (data) => {
                    document.getElementById('status').textContent = data.message;
                });
                
                // Update metrics every 5 seconds
                setInterval(() => {
                    fetch('/api/metrics')
                        .then(response => response.json())
                        .then(data => updateMetrics(data))
                        .catch(error => console.error('Error fetching metrics:', error));
                }, 5000);
                
                function updateMetrics(metrics) {
                    const container = document.getElementById('metrics');
                    container.innerHTML = '';
                    
                    for (const [key, value] of Object.entries(metrics)) {
                        const card = document.createElement('div');
                        card.className = 'metric-card';
                        card.innerHTML = `
                            <div class="metric-label">${key.replace(/_/g, ' ').replace(/\\b\\w/g, l => l.toUpperCase())}</div>
                            <div class="metric-value">${value.current.toFixed(4)}</div>
                            <div>Mean: ${value.mean.toFixed(4)} ± ${value.std.toFixed(4)}</div>
                        `;
                        container.appendChild(card);
                    }
                }
                
                // Initial load
                updateMetrics({});
            </script>
        </body>
        </html>
        """
        return html_template
    
    def run(self, threaded: bool = True):
        """Run the web dashboard."""
        if self.app and self.socketio:
            print(f"Starting web dashboard at http://{self.config.dashboard_host}:{self.config.dashboard_port}")
            
            if threaded:
                # Run in separate thread
                import threading
                thread = threading.Thread(
                    target=lambda: self.socketio.run(
                        self.app,
                        host=self.config.dashboard_host,
                        port=self.config.dashboard_port,
                        debug=self.config.dashboard_debug
                    )
                )
                thread.daemon = True
                thread.start()
                return thread
            else:
                self.socketio.run(
                    self.app,
                    host=self.config.dashboard_host,
                    port=self.config.dashboard_port,
                    debug=self.config.dashboard_debug
                )
    
    def emit_update(self, event: str, data: Dict[str, Any]):
        """Emit update to dashboard clients."""
        if self.socketio:
            self.socketio.emit(event, data)

class PixelizationVisualizer:
    """Main visualization and monitoring system."""
    
    def __init__(self, config: VisualizationConfig, experiment_name: str = "neural_pixelization"):
        self.config = config
        self.experiment_name = experiment_name
        
        # Initialize components
        self.metrics_tracker = MetricsTracker(config)
        self.tensorboard_logger = TensorBoardLogger(config, experiment_name)
        self.web_dashboard = WebDashboard(config, self.metrics_tracker)
        
        # System monitoring thread
        self.monitoring_thread = None
        self.monitoring_active = False
        
        if config.monitor_system:
            self._start_system_monitoring()
        
        # Start web dashboard
        if config.use_web_dashboard:
            self.web_dashboard.run(threaded=True)
    
    def _start_system_monitoring(self):
        """Start system monitoring thread."""
        self.monitoring_active = True
        
        def monitor_loop():
            while self.monitoring_active:
                self.metrics_tracker.update_system_metrics()
                time.sleep(self.config.monitor_interval)
        
        self.monitoring_thread = threading.Thread(target=monitor_loop)
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
    
    def log_training_step(self, metrics: Dict[str, float], step: int, phase: str = "train"):
        """Log training step metrics."""
        # Update metrics tracker
        self.metrics_tracker.update_metrics(metrics, step, phase)
        
        # Log to TensorBoard
        for key, value in metrics.items():
            self.tensorboard_logger.log_scalar(f"{phase}/{key}", value, step)
        
        # Emit to web dashboard
        if self.web_dashboard.socketio:
            self.web_dashboard.emit_update('metrics_update', {
                'step': step,
                'phase': phase,
                'metrics': metrics
            })
    
    def log_images(self, images_dict: Dict[str, Union[torch.Tensor, np.ndarray]], step: int):
        """Log images to TensorBoard and save samples."""
        for tag, images in images_dict.items():
            # Log to TensorBoard
            if isinstance(images, torch.Tensor) and images.dim() == 4:
                # Batch of images
                self.tensorboard_logger.log_images(tag, images[:4], step)  # Log first 4
            else:
                # Single image
                self.tensorboard_logger.log_image(tag, images, step)
            
            # Save sample images
            if self.config.generate_samples:
                self._save_sample_images(tag, images, step)
    
    def _save_sample_images(self, tag: str, images: Union[torch.Tensor, np.ndarray], step: int):
        """Save sample images to disk."""
        if isinstance(images, torch.Tensor):
            images = images.detach().cpu().numpy()
        
        # Normalize to [0, 1] if needed
        if images.max() > 1.0:
            images = images / 255.0
        
        # Handle batch dimension
        if images.ndim == 4:
            for i, img in enumerate(images[:self.config.num_samples]):
                self._save_single_image(img, f"{tag}_step_{step:06d}_sample_{i}.png")
        else:
            self._save_single_image(images, f"{tag}_step_{step:06d}.png")
    
    def _save_single_image(self, image: np.ndarray, filename: str):
        """Save single image."""
        if image.ndim == 3 and image.shape[0] in [1, 3]:
            # CHW format
            image = image.transpose(1, 2, 0)
        
        if image.shape[2] == 1:
            # Grayscale
            image = image.squeeze(2)
            cmap = 'gray'
        else:
            cmap = None
        
        save_path = self.config.output_dir / "samples" / filename
        
        plt.figure(figsize=(8, 8))
        plt.imshow(image, cmap=cmap)
        plt.axis('off')
        plt.tight_layout()
        plt.savefig(save_path, dpi=self.config.plot_dpi, bbox_inches='tight')
        plt.close()
    
    def generate_training_report(self, save_path: Optional[str] = None) -> str:
        """Generate comprehensive training report."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Get metrics summary
        metrics_summary = self.metrics_tracker.get_metrics_summary()
        
        # Generate plots
        training_fig = self.metrics_tracker.plot_training_curves()
        system_fig = self.metrics_tracker.plot_system_metrics()
        
        # Create report
        report = f"""
# Neural Pixelization Training Report

**Generated:** {timestamp}
**Experiment:** {self.experiment_name}

## Metrics Summary

"""
        
        for metric_name, stats in metrics_summary.items():
            report += f"### {metric_name.replace('_', ' ').title()}\n"
            report += f"- Current: {stats['current']:.6f}\n"
            report += f"- Mean: {stats['mean']:.6f} ± {stats['std']:.6f}\n"
            report += f"- Range: [{stats['min']:.6f}, {stats['max']:.6f}]\n"
            report += f"- Samples: {stats['count']}\n\n"
        
        report += "## Training Progress\n\n"
        report += "See generated plots for detailed training curves and system metrics.\n\n"
        
        # Save report
        if not save_path:
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            save_path = self.config.output_dir / f"training_report_{timestamp_str}.md"
        
        with open(save_path, 'w') as f:
            f.write(report)
        
        print(f"Training report saved to: {save_path}")
        return report
    
    def close(self):
        """Clean up resources."""
        # Stop system monitoring
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        
        # Close TensorBoard
        self.tensorboard_logger.close()
        
        print("Visualization system closed")

# Utility functions
def create_visualizer(experiment_name: str = "neural_pixelization", **config_overrides) -> PixelizationVisualizer:
    """Create visualizer with custom configuration."""
    config = VisualizationConfig(**config_overrides)
    return PixelizationVisualizer(config, experiment_name)

def plot_model_architecture(model: nn.Module, input_size: Tuple[int, ...], save_path: Optional[str] = None):
    """Plot model architecture diagram."""
    try:
        from torchviz import make_dot
        
        # Create dummy input
        dummy_input = torch.randn(1, *input_size)
        
        # Forward pass
        output = model(dummy_input)
        
        # Generate graph
        dot = make_dot(output, params=dict(model.named_parameters()))
        
        if save_path:
            dot.render(save_path, format='png', cleanup=True)
            print(f"Model architecture saved to: {save_path}.png")
        
        return dot
        
    except ImportError:
        print("torchviz not available. Install with: pip install torchviz")
        return None

# Example usage and testing
if __name__ == "__main__":
    print("Neural Pixelization System - Visualization and Monitoring")
    print("=" * 60)
    
    # Configuration
    config = VisualizationConfig(
        output_dir="test_visualization",
        use_tensorboard=TENSORBOARD_AVAILABLE,
        use_web_dashboard=WEB_DASHBOARD_AVAILABLE,
        monitor_system=SYSTEM_MONITORING_AVAILABLE,
        generate_samples=True
    )
    
    print(f"Visualization configuration:")
    print(f"  TensorBoard: {'✓' if config.use_tensorboard else '✗'}")
    print(f"  Web dashboard: {'✓' if config.use_web_dashboard else '✗'}")
    print(f"  System monitoring: {'✓' if config.monitor_system else '✗'}")
    print(f"  Output directory: {config.output_dir}")
    print()
    
    # Initialize visualizer
    print("Initializing visualization system...")
    visualizer = PixelizationVisualizer(config, "test_experiment")
    
    print("Visualization system initialized!")
    
    # Simulate training data
    print("Simulating training data...")
    
    for step in range(100):
        # Simulate training metrics
        train_metrics = {
            'loss': 1.0 - (step / 100) + np.random.normal(0, 0.1),
            'accuracy': (step / 100) + np.random.normal(0, 0.05),
            'learning_rate': 0.001 * (0.95 ** (step // 10))
        }
        
        visualizer.log_training_step(train_metrics, step, "train")
        
        # Simulate validation metrics every 10 steps
        if step % 10 == 0:
            val_metrics = {
                'loss': train_metrics['loss'] + np.random.normal(0, 0.05),
                'accuracy': train_metrics['accuracy'] + np.random.normal(0, 0.02)
            }
            visualizer.log_training_step(val_metrics, step, "val")
        
        # Simulate image logging every 20 steps
        if step % 20 == 0:
            # Create dummy images
            dummy_images = {
                'input': np.random.rand(4, 3, 64, 64),
                'output': np.random.rand(4, 3, 64, 64),
                'target': np.random.rand(4, 3, 64, 64)
            }
            visualizer.log_images(dummy_images, step)
        
        time.sleep(0.1)  # Simulate training time
    
    print("Training simulation completed!")
    
    # Generate plots
    print("Generating plots...")
    training_fig = visualizer.metrics_tracker.plot_training_curves()
    if training_fig:
        print("Training curves generated ✓")
    
    system_fig = visualizer.metrics_tracker.plot_system_metrics()
    if system_fig:
        print("System metrics generated ✓")
    
    # Generate report
    print("Generating training report...")
    report = visualizer.generate_training_report()
    print("Training report generated ✓")
    
    # Keep dashboard running for a bit
    if WEB_DASHBOARD_AVAILABLE and config.use_web_dashboard:
        print(f"\nWeb dashboard running at: http://{config.dashboard_host}:{config.dashboard_port}")
        print("Press Ctrl+C to stop...")
        
        try:
            time.sleep(30)  # Run for 30 seconds
        except KeyboardInterrupt:
            pass
    
    # Cleanup
    print("\nCleaning up...")
    visualizer.close()
    
    print("Visualization system test completed!")